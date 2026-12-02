import cv2

# CAR class IDs ใน COCO
CAR_CLASSES = {1, 2, 3, 5, 7}

_tracked_ids: set[int] = set()   # track_id ที่นับไปแล้ว


def check(class_id: int, cx: int, cy: int,
          track_id: int, wall_line_x: int, car_line_y: int) -> bool:
    """
    คืน True ถ้านับรถคันใหม่ได้
    (รถข้ามเส้นนับลงมา และยังไม่เคยนับ track_id นี้)
    """
    if class_id not in CAR_CLASSES:
        return False
    if cx > wall_line_x and cy > car_line_y:
        if track_id not in _tracked_ids:
            _tracked_ids.add(track_id)
            return True
    return False


def get_count() -> int:
    return len(_tracked_ids)


def draw(frame, x1, y1, x2, y2):
    cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 0), 2)
