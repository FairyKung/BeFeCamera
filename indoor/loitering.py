import time
import config

_first_seen:     dict[int, float] = {}
_last_positions: dict[int, tuple] = {}


def check(track_id: int, cx: int, cy: int) -> float:
    """คืนวินาทีที่อยู่นิ่ง, 0.0 = ยังไม่ถึง threshold"""
    gx, gy   = cx // config.LOITERING_GRID, cy // config.LOITERING_GRID
    grid_key = (gx, gy)
    prev     = _last_positions.get(track_id)
    _last_positions[track_id] = grid_key

    if prev is not None and prev != grid_key:
        _first_seen[track_id] = time.time()
        return 0.0

    if track_id not in _first_seen:
        _first_seen[track_id] = time.time()

    elapsed = time.time() - _first_seen[track_id]
    return elapsed if elapsed >= config.LOITERING_SEC else 0.0


def cleanup(active_ids: set):
    for tid in list(_first_seen):
        if tid not in active_ids:
            _first_seen.pop(tid, None)
            _last_positions.pop(tid, None)
