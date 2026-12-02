import cv2


def check(cx: int, wall_line_x: int) -> bool:
    """คืน True ถ้าคนอยู่ฝั่งซ้ายเส้นกำแพง (เข้าพื้นที่ห้าม)"""
    return cx < wall_line_x


def draw(frame, x1, y1, x2, y2, wall_line_x: int):
    """วาด bbox แดงและเส้นกำแพง"""
    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
    cv2.putText(frame, "⚠ WALL CLIMBING", (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
