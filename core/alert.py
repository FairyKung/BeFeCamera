import time
import config

_last_alert: dict[str, float] = {}


def can_alert(key: str) -> bool:
    now = time.time()
    if now - _last_alert.get(key, 0) >= config.COOLDOWN_SEC:
        _last_alert[key] = now
        return True
    return False


def beep(freq: int = 1500, duration: int = 300):
    try:
        import winsound
        winsound.Beep(freq, duration)
    except Exception:
        pass


def draw_box(frame, x1, y1, x2, y2, label, color):
    import cv2
    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
    (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.65, 2)
    cv2.rectangle(frame, (x1, y1 - th - 10), (x1 + tw + 6, y1), color, -1)
    cv2.putText(frame, label, (x1 + 3, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
