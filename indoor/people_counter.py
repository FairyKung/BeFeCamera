# ============================================================
# นับคนเข้า-ออก (top-down view)
# คนเดินข้ามเส้นแนวนอน:
#   - เคลื่อนจากบน→ล่าง = เข้า (enter)
#   - เคลื่อนจากล่าง→บน = ออก (exit)
# ============================================================

_prev_cy: dict[int, int] = {}    # track_id -> cy ก่อนหน้า
_counted: dict[int, str] = {}    # track_id -> ทิศที่นับไปแล้ว (กันนับซ้ำ)

_enter_count = 0
_exit_count  = 0


def check(track_id: int, cy: int, line_y: int):
    """
    ตรวจว่าคนข้ามเส้นหรือยัง
    line_y = ตำแหน่ง y ของเส้นนับ (pixel)
    """
    global _enter_count, _exit_count

    prev = _prev_cy.get(track_id)
    _prev_cy[track_id] = cy

    if prev is None:
        return  # เพิ่งเห็นครั้งแรก ยังบอกทิศไม่ได้

    # ข้ามจากบน → ล่าง = เข้า
    if prev < line_y <= cy and _counted.get(track_id) != "enter":
        _enter_count += 1
        _counted[track_id] = "enter"

    # ข้ามจากล่าง → บน = ออก
    elif prev > line_y >= cy and _counted.get(track_id) != "exit":
        _exit_count += 1
        _counted[track_id] = "exit"


def cleanup(active_ids: set):
    """ลบ track ที่หายไปแล้ว"""
    for tid in list(_prev_cy):
        if tid not in active_ids:
            _prev_cy.pop(tid, None)
            _counted.pop(tid, None)


def get_counts() -> dict:
    """คืนจำนวนเข้า ออก และคงเหลือในอาคาร"""
    return {
        "enter":   _enter_count,
        "exit":    _exit_count,
        "inside":  _enter_count - _exit_count,
    }