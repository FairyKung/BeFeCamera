import cv2
import os
import numpy as np
import threading
from ultralytics import YOLO

import config
from core.alert import can_alert, beep, draw_box
from indoor  import loitering, falling, fighting, after_hours, people_counter
from outdoor import wall_climbing, car_counter

model = YOLO(config.MODEL_PATH)

# กล้องสองตัว
cap_indoor  = cv2.VideoCapture(config.INDOOR_CAMERA)
cap_outdoor = cv2.VideoCapture(config.OUTDOOR_CAMERA)
w_in = int(cap_indoor.get(cv2.CAP_PROP_FRAME_WIDTH))  or 640
h_in = int(cap_indoor.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 480
people_line_y = int(h_in * config.PEOPLE_LINE_RATIO)

# โหลด homography matrix ของกล้องใน
_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_H_PATH = os.path.join(_BASE, "calibrations", "homography_indoor.npy")

H_indoor = None
try:
    H_indoor = np.load(_H_PATH)
    print(f"✅ โหลด homography_indoor.npy สำเร็จ")
except Exception as e:
    print(f"⚠️ โหลด homography ไม่ได้ จะใช้ SCENE แบบเดิม: {e}")

# smoothing state (ALPHA)
ALPHA = 0.3
_smooth_pos: dict[int, tuple] = {}   # tid -> (x, z)

# ขอบเขต clamping (กันโมเดลหลุดฉาก)
X_MIN, X_MAX = -4.0, 4.0
Z_MIN, Z_MAX = -20.0, 0.0

SCENE_W = 6.0
SCENE_D = 22.0
SCENE_OFFSET_Z = -5.0

def predict_3d_pos(tid, cx, foot_y):
    """แปลงพิกัดกล้อง 2D → 3D ด้วยการคำนวณตรง + smoothing + clamp"""
    # แกน X: ซ้าย-ขวา จาก cx
    x3d = (cx / w_in - 0.5) * SCENE_W

    # แกน Z: หน้า-หลัง จาก foot_y (จุดเท้า)
    # foot_y น้อย = ไกล/หลัง (z ลบ), foot_y มาก = ใกล้/หน้า (z บวก)
    z3d = (foot_y / h_in - 0.5) * SCENE_D + SCENE_OFFSET_Z

    # smoothing (ALPHA)
    if tid in _smooth_pos:
        px, pz = _smooth_pos[tid]
        x3d = ALPHA * x3d + (1 - ALPHA) * px
        z3d = ALPHA * z3d + (1 - ALPHA) * pz
    _smooth_pos[tid] = (x3d, z3d)

    # clamp ขอบเขต
    x3d = max(X_MIN, min(X_MAX, x3d))
    z3d = max(Z_MIN, min(Z_MAX, z3d))

    return round(x3d, 3), round(z3d, 3)

w_out = int(cap_outdoor.get(cv2.CAP_PROP_FRAME_WIDTH))  or 640
h_out = int(cap_outdoor.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 480
wall_line_x = int(w_out * config.WALL_LINE_RATIO)
car_line_y  = int(h_out * config.CAR_LINE_RATIO)

# state แชร์กับ Flask
global_data: dict = {
    # indoor
    "person_count"    : 0,
    "indoor_status"   : "NORMAL",
    "indoor_behaviors": [],
    "has_person"      : False,
    "person_positions": [],
    # outdoor
    "car_count"       : 0,
    "outdoor_status"  : "NORMAL",
    "has_car"         : False,
}

_lock = threading.Lock()


# ============================================================
# INDOOR FRAME GENERATOR
# ============================================================
def generate_indoor():
    while cap_indoor.isOpened():
        ret, frame = cap_indoor.read()
        if not ret:
            break

        results = model.track(frame, persist=True, classes=[0], conf=0.25, imgsz=640, verbose=False, show=False)

        people    = []
        behaviors = []
        alert_any = False
        person_foot_y = {}

        if results[0].boxes.id is not None:
            boxes     = results[0].boxes.xyxy.cpu().numpy()
            track_ids = results[0].boxes.id.cpu().numpy().astype(int)
            active    = set(track_ids.tolist())
            loitering.cleanup(active)
            falling.cleanup(active)
            loitering.cleanup(active)
            falling.cleanup(active)
            people_counter.cleanup(active)
            for tid in list(_smooth_pos):
                if tid not in active:
                    _smooth_pos.pop(tid, None)

            for box, tid in zip(boxes, track_ids):
                x1, y1, x2, y2 = map(int, box)
                cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                person_foot_y[int(tid)] = y2   # y2 = ขอบล่าง bbox = ฐานเท้า
                people.append((cx, cy, int(tid)))
                people_counter.check(int(tid), cy, people_line_y)   # นับเข้า-ออก
                label, color = f"ID:{tid}", (0, 200, 0)

                if falling.check(int(tid), x1, y1, x2, y2):
                    alert_any = True
                    if can_alert(f"fall:{tid}"):
                        behaviors.append(f"🚨 FALLING ID:{tid}")
                        beep(800, 500)
                    label, color = f"ID:{tid} ⚠FALLING", (0, 165, 255)

                else:
                    # loitering เตือนเฉพาะนอกเวลาทำการเท่านั้น
                    elapsed = loitering.check(int(tid), cx, cy)
                    if elapsed > 0 and after_hours.is_after_hours():
                        alert_any = True
                        if can_alert(f"loit:{tid}"):
                            behaviors.append(f"⚠️ LOITERING ID:{tid} ({elapsed:.0f}s) [นอกเวลา]")
                            beep(1200, 300)
                        label, color = f"ID:{tid} ⚠LOIT {elapsed:.0f}s", (0, 100, 255)

                draw_box(frame, x1, y1, x2, y2, label, color)
        # ตรวจนอกเวลาทำการ
        if after_hours.check(len(people)):
            if can_alert("after_hours"):
                behaviors.append(f"🚨 พบคนนอกเวลาทำการ ({after_hours.get_time_status()})")
                beep(1800, 600)
                alert_any = True
        pairs = fighting.check(people)
        if pairs:
            alert_any = True
            for (i, j) in pairs:
                cx1, cy1, _ = people[i]
                cx2, cy2, _ = people[j]
                mid_x, mid_y = (cx1 + cx2) // 2, (cy1 + cy2) // 2
                cv2.circle(frame, (mid_x, mid_y), 45, (0, 0, 255), 3)
                cv2.putText(frame, "⚠ FIGHTING", (mid_x - 65, mid_y - 55),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            key = f"fight:{min(p[2] for p in people)}"
            if can_alert(key):
                behaviors.append(f"🚨 FIGHTING {len(pairs)} คู่")
                beep(2000, 600)

                # วาดเส้นนับคนเข้า-ออก
        cv2.line(frame, (0, people_line_y), (w_in, people_line_y), (255, 200, 0), 2)
        cv2.putText(frame, "COUNT LINE", (10, people_line_y - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 200, 0), 1)

        cv2.rectangle(frame, (0, 0), (280, 30), (20, 20, 20), -1)

        positions_3d = []
        for (cx, cy, tid) in people:
            # ใช้จุดฐานเท้าแทนจุดกลาง (แม่นกว่าสำหรับ homography)
            foot_y = person_foot_y.get(tid, cy)
            x3d, z3d = predict_3d_pos(tid, cx, foot_y)
            positions_3d.append({"tid": tid, "x": x3d, "z": z3d})

        with _lock:
            global_data.update({
                "person_count"    : len(people),
                "has_person"      : len(people) > 0,
                "indoor_behaviors": behaviors,
                "indoor_status"   : "🚨 DANGER" if alert_any else "NORMAL",
                "person_positions": positions_3d,
                "time_status"     : after_hours.get_time_status(),
                "people_flow"     : people_counter.get_counts(),
            })

        _, buf = cv2.imencode(".jpg", frame)
        yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + buf.tobytes() + b"\r\n")


# ============================================================
# OUTDOOR FRAME GENERATOR
# ============================================================
def generate_outdoor():
    while cap_outdoor.isOpened():
        ret, frame = cap_outdoor.read()
        if not ret:
            break

        results = model.track(frame, persist=True,
                              classes=[0, 1, 2, 3, 5, 7], verbose=False, show=False)

        cv2.line(frame, (wall_line_x, 0), (wall_line_x, h_out), (0, 0, 255), 2)
        cv2.line(frame, (wall_line_x, car_line_y), (w_out, car_line_y), (255, 0, 0), 2)

        is_climbing = False
        has_car     = False

        if results[0].boxes.id is not None:
            boxes     = results[0].boxes.xyxy.cpu().numpy()
            class_ids = results[0].boxes.cls.cpu().numpy().astype(int)
            track_ids = results[0].boxes.id.cpu().numpy().astype(int)

            for box, cid, tid in zip(boxes, class_ids, track_ids):
                x1, y1, x2, y2 = map(int, box)
                cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

                if cid == 0:   # คน
                    if wall_climbing.check(cx, wall_line_x):
                        is_climbing = True
                        if can_alert(f"climb:{tid}"):
                            beep(1500, 400)
                        wall_climbing.draw(frame, x1, y1, x2, y2, wall_line_x)
                    else:
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

                else:          # รถ
                    has_car = True
                    car_counter.draw(frame, x1, y1, x2, y2)
                    if car_counter.check(cid, cx, cy, int(tid), wall_line_x, car_line_y):
                        beep(2000, 200)

        cv2.putText(frame, f"Vehicles: {car_counter.get_count()}",
                    (w_out - 210, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

        with _lock:
            global_data.update({
                "car_count"     : car_counter.get_count(),
                "has_car"       : has_car,
                "outdoor_status": "🚨 DANGER! WALL CLIMBING" if is_climbing else "NORMAL",
            })

        _, buf = cv2.imencode(".jpg", frame)
        yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + buf.tobytes() + b"\r\n")
