from __future__ import annotations

from ..core import Case, FrameResult
from ..plates import PlateFinder


class Rule:
    """A rule watches frames and emits candidate cases once the video ends.

    Rules only propose candidates. Every case goes to a human reviewer before
    anything is reported, so rules should prefer recall over precision.
    """

    name = "rule"

    def __init__(self, plates: PlateFinder):
        self.plates = plates

    def update(self, frame: FrameResult) -> None:
        raise NotImplementedError

    def finalize(self) -> list[Case]:
        raise NotImplementedError
