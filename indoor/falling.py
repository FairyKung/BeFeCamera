import config

_fall_counter: dict[int, int] = {}


def check(track_id: int, x1: int, y1: int, x2: int, y2: int) -> bool:
    """คืน True ถ้า bbox แนวนอน > แนวตั้ง ต่อเนื่องหลาย frame"""
    bw, bh = x2 - x1, y2 - y1
    if bh == 0:
        return False

    if bw / bh > config.FALL_RATIO:
        _fall_counter[track_id] = _fall_counter.get(track_id, 0) + 1
    else:
        _fall_counter[track_id] = 0

    return _fall_counter.get(track_id, 0) >= config.FALL_CONFIRM_FRAMES


def cleanup(active_ids: set):
    for tid in list(_fall_counter):
        if tid not in active_ids:
            _fall_counter.pop(tid, None)
