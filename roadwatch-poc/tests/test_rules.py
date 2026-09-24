import cv2
import numpy as np

from roadwatch.core import Detection, FrameResult
from roadwatch.plates import find_plate_heuristic
from roadwatch.rules import BlackSmokeRule, CrosswalkRule, MissingPlateRule
from roadwatch.rules.black_smoke import smoke_score
from roadwatch.rules.crosswalk import find_zebra_band

RNG = np.random.default_rng(0)


def road(h=720, w=1280):
    """Mid-grey asphalt with a little texture."""
    img = np.full((h, w, 3), 115, np.uint8)
    noise = RNG.integers(-12, 12, (h, w, 1))
    return np.clip(img.astype(int) + noise, 0, 255).astype(np.uint8)


class StubPlates:
    def __init__(self, found):
        self.found = found

    def find(self, image, box):
        return ((0, 0, 10, 5), 1.0) if self.found else None


def car_rear(with_text=True):
    crop = np.full((260, 320, 3), (60, 60, 150), np.uint8)  # red car body
    cv2.rectangle(crop, (100, 170), (220, 222), (255, 255, 255), -1)
    if with_text:
        cv2.putText(crop, "AB 1234", (106, 207), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
    return crop


def test_plate_heuristic_finds_plate_with_characters():
    found = find_plate_heuristic(car_rear())
    assert found is not None
    (x1, y1, x2, y2), _ = found
    assert 90 <= x1 <= 110 and 160 <= y1 <= 180 and 210 <= x2 <= 230 and 212 <= y2 <= 232


def test_plate_heuristic_ignores_blank_white_panel():
    assert find_plate_heuristic(car_rear(with_text=False)) is None


def frames_with(detections, n, image=None):
    image = road() if image is None else image
    return [FrameResult(i * 6, i * 0.2, image, detections) for i in range(n)]


def test_missing_plate_flags_vehicle_never_showing_a_plate():
    det = Detection(7, "car", 0.9, (400, 300, 700, 600))
    rule = MissingPlateRule(StubPlates(found=False))
    for frame in frames_with([det], 8):
        rule.update(frame)
    cases = rule.finalize()
    assert [c.track_id for c in cases] == [7]
    assert cases[0].extra == {"good_views": 8, "plate_hits": 0}


def test_missing_plate_ignores_vehicle_with_plate_or_too_small():
    big = Detection(1, "car", 0.9, (400, 300, 700, 600))
    small = Detection(2, "car", 0.9, (10, 10, 90, 60))
    with_plate = MissingPlateRule(StubPlates(found=True))
    too_small = MissingPlateRule(StubPlates(found=False))
    for frame in frames_with([big], 8):
        with_plate.update(frame)
    for frame in frames_with([small], 8):
        too_small.update(frame)
    assert with_plate.finalize() == []
    assert too_small.finalize() == []


def smoky_frame(box):
    img = road()
    x1, y1, x2, y2 = box
    cx, cy = (x1 + x2) // 2, y2 + 20
    # Soft, dark plume below the rear bumper.
    plume = np.zeros(img.shape[:2], np.float32)
    cv2.ellipse(plume, (cx, cy), ((x2 - x1) // 2, 70), 0, 0, 360, 1.0, -1)
    plume = cv2.GaussianBlur(plume, (0, 0), 15)[..., None]
    return (img * (1 - 0.75 * plume)).astype(np.uint8)


def test_smoke_score_separates_plume_from_clean_road():
    box = (500, 200, 780, 420)
    assert smoke_score(smoky_frame(box), box) > 0.45
    assert smoke_score(road(), box) < 0.2


def test_black_smoke_rule_needs_persistence():
    box = (500, 200, 780, 420)
    truck = Detection(3, "truck", 0.9, box)
    rule = BlackSmokeRule(StubPlates(found=True))
    for frame in frames_with([truck], 2, smoky_frame(box)):
        rule.update(frame)
    assert rule.finalize() == []
    for frame in frames_with([truck], 2, smoky_frame(box)):
        rule.update(frame)
    assert [c.track_id for c in rule.finalize()] == [3]


def zebra_frame():
    img = road()
    for x in range(100, 1200, 90):  # white bars across the road
        cv2.rectangle(img, (x, 520), (x + 45, 580), (245, 245, 245), -1)
    return img


def test_find_zebra_band():
    band = find_zebra_band(zebra_frame())
    assert band is not None
    assert 510 <= band[0] <= 530 and 570 <= band[1] <= 590
    assert find_zebra_band(road()) is None


def test_crosswalk_rule_flags_vehicle_passing_pedestrian_on_crossing():
    person = Detection(1, "person", 0.9, (600, 420, 640, 550))
    car = Detection(9, "car", 0.9, (700, 400, 950, 560))
    far_car = Detection(10, "car", 0.9, (700, 200, 950, 330))  # not on the crossing
    rule = CrosswalkRule(StubPlates(found=True))
    for frame in frames_with([person, car, far_car], 3, zebra_frame()):
        rule.update(frame)
    assert [c.track_id for c in rule.finalize()] == [9]
