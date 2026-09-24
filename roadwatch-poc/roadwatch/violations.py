"""Human-facing info for each rule: what it is, the fine, and where to report it.

Fines are the 2569 (2026) maximums reported in the press; the fine actually
settled is often lower. Check before relying on these numbers.
"""

VIOLATIONS = {
    "missing_plate": {
        "name_th": "ไม่ติดแผ่นป้ายทะเบียน / ปิดบังป้ายทะเบียน",
        "fine_th": "ปรับไม่เกิน 2,000 บาท",
        "agency_th": "กรมการขนส่งทางบก (สายด่วน 1584) หรือ ตำรวจจราจร (1197)",
        "channel_url": "https://ins.dlt.go.th/cmpweb/",
    },
    "black_smoke": {
        "name_th": "รถควันดำเกินมาตรฐาน",
        "fine_th": "ปรับสูงสุด 5,000 บาท (ต้องเรียกรถตรวจวัดค่าควันก่อน)",
        "agency_th": "กรมการขนส่งทางบก (สายด่วน 1584)",
        "channel_url": "https://ins.dlt.go.th/cmpweb/",
    },
    "crosswalk_no_yield": {
        "name_th": "ไม่หยุดรถให้คนข้ามทางม้าลาย",
        "fine_th": "ปรับ 4,000 บาท ตัด 1 คะแนน",
        "agency_th": "ตำรวจจราจร (แอป Police I Lert U / 1197)",
        "channel_url": None,
    },
}


def report_text(case: dict) -> str:
    """Draft complaint text the reviewer can paste into the agency's form."""
    info = VIOLATIONS.get(case["rule"], {})
    lines = [
        f"เรื่อง: แจ้งเบาะแส{info.get('name_th', case['rule'])}",
        f"ประเภทรถ: {case.get('vehicle_type_th') or case.get('cls_name', '-')}",
        f"ทะเบียน: {case.get('plate_text') or '(ระบุ)'} {case.get('plate_province') or ''}".rstrip(),
        f"วันเวลา: {case.get('wall_time_th') or '(ระบุวันเวลา)'}",
    ]
    if case.get("lat") is not None:
        lines.append(
            f"สถานที่: {case.get('place_note') or ''} พิกัด {case['lat']:.6f}, {case['lon']:.6f} "
            f"(https://maps.google.com/?q={case['lat']:.6f},{case['lon']:.6f})".replace("  ", " ")
        )
    else:
        lines.append(f"สถานที่: {case.get('place_note') or '(ระบุสถานที่)'}")
    lines.append(
        "รายละเอียด: ผู้แจ้งบันทึกภาพจากกล้องติดรถ พบการกระทำความผิดตามคลิปวิดีโอและภาพที่แนบ"
        + (f" — {case['notes']}" if case.get("notes") else "")
    )
    lines.append("ผู้แจ้งประสงค์ขอรับส่วนแบ่งค่าปรับตามระเบียบ")
    return "\n".join(lines)


VEHICLE_TH = {"car": "รถยนต์", "motorcycle": "รถจักรยานยนต์", "bus": "รถโดยสาร", "truck": "รถบรรทุก"}
