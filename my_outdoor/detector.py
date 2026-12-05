import os
import cv2
import numpy as np
from core.alert import can_alert, beep

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class OutdoorDetector:
    def __init__(self):
        self.tracked_car_ids = set()
        self.tracked_person_ids = set()

        # โหลด Homography Matrix ภายนอกของคุณ
        homo_path = os.path.join(BASE_DIR, "calibrations", "homography_outdoor.npy")
        self.H = None
        if os.path.exists(homo_path):
            try:
                self.H = np.load(homo_path)
                print("✅ โหลด homography_outdoor.npy สำเร็จ")
            except Exception as e:
                print(f"⚠️ โหลด homography_outdoor.npy ไม่ได้: {e}")

        # Path โมเดล 3D ภายนอกของคุณ (ให้เพื่อนฝั่ง Dashboard ดึงไปแสดงผล)
        self.assets_3d = {
            "scene": os.path.join(BASE_DIR, "models", "smart_parking_empty.glb"),
            "person": os.path.join(BASE_DIR, "models", "lego.glb"),
            "car": os.path.join(BASE_DIR, "models", "white_car.glb"),
        }

    def pixel_to_3d(self, cx, foot_y):
        """แปลงพิกัดกล้อง (cx, foot_y) -> พิกัด 3D (x, z) ด้วย Homography"""
        if self.H is None:
            return round(float(cx), 3), round(float(foot_y), 3)
        pt = np.array([[[float(cx), float(foot_y)]]], dtype=np.float32)
        transformed = cv2.perspectiveTransform(pt, self.H)
        x3d = float(transformed[0][0][0])
        z3d = float(transformed[0][0][1])
        return round(x3d, 3), round(z3d, 3)

    def process(self, frame, results, wall_line_x, car_line_y):
        """รับ frame และ results จาก YOLO ของระบบหลัก มาประมวลผลและคืนค่าให้ Dashboard"""
        h, w = frame.shape[:2]

        # วาดเส้นแจ้งเตือนลงบนภาพ
        cv2.line(frame, (wall_line_x, 0), (wall_line_x, h), (0, 0, 255), 2)
        cv2.line(frame, (wall_line_x, car_line_y), (w, car_line_y), (255, 0, 0), 2)

        is_climbing = False
        is_collision = False
        has_car = False
        cars_in_frame = []
        person_count_current = 0
        outdoor_positions_3d = []

        if results[0].boxes.id is not None:
            class_ids = results[0].boxes.cls.cpu().numpy().astype(int)
            boxes = results[0].boxes.xyxy.cpu().numpy()
            track_ids = results[0].boxes.id.cpu().numpy().astype(int)

            for box, class_id, track_id in zip(boxes, class_ids, track_ids):
                x1, y1, x2, y2 = map(int, box)
                cx = (x1 + x2) // 2
                cy = y2
                x3d, z3d = self.pixel_to_3d(cx, cy)

                # 1. ตรวจจับคน (Class 0)
                if class_id == 0:
                    person_count_current += 1
                    self.tracked_person_ids.add(int(track_id))

                    if cx < wall_line_x:
                        is_climbing = True
                        if can_alert(f"climb:{track_id}"):
                            beep(1500, 400)
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
                        cv2.putText(frame, "PERSON (CLIMBING)", (x1, y1 - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
                    else:
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        cv2.putText(frame, f"PERSON ID:{track_id}", (x1, y1 - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

                    outdoor_positions_3d.append({
                        "tid": int(track_id), "type": "person", "x": x3d, "z": z3d
                    })

                # 2. ตรวจจับรถยนต์ (Class 1, 2, 3, 5, 7)
                elif class_id in [1, 2, 3, 5, 7]:
                    has_car = True
                    if cx > wall_line_x and cy > car_line_y:
                        if int(track_id) not in self.tracked_car_ids:
                            self.tracked_car_ids.add(int(track_id))
                            beep(2000, 200)

                    cars_in_frame.append({
                        "id": int(track_id), "x1": x1, "y1": y1, "x2": x2, "y2": y2
                    })
                    outdoor_positions_3d.append({
                        "tid": int(track_id), "type": "car", "x": x3d, "z": z3d
                    })

                    cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 0), 2)
                    cv2.putText(frame, f"CAR ID:{track_id}", (x1, y1 - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)

            # 3. ตรวจสอบการชนกันของรถ (Overlap Ratio > 25%)
            num_cars = len(cars_in_frame)
            for i in range(num_cars):
                for j in range(i + 1, num_cars):
                    c1, c2 = cars_in_frame[i], cars_in_frame[j]
                    ix1, iy1 = max(c1["x1"], c2["x1"]), max(c1["y1"], c2["y1"])
                    ix2, iy2 = min(c1["x2"], c2["x2"]), min(c1["y2"], c2["y2"])
                    overlap_area = max(0, ix2 - ix1) * max(0, iy2 - iy1)

                    area_c1 = (c1["x2"] - c1["x1"]) * (c1["y2"] - c1["y1"])
                    area_c2 = (c2["x2"] - c2["x1"]) * (c2["y2"] - c2["y1"])
                    min_area = min(area_c1, area_c2)
                    overlap_ratio = (overlap_area / min_area) if min_area > 0 else 0

                    if overlap_ratio > 0.25:
                        is_collision = True
                        if can_alert(f"collision:{c1['id']}_{c2['id']}"):
                            beep(2000, 500)
                        cv2.rectangle(frame, (c1["x1"], c1["y1"]), (c1["x2"], c1["y2"]), (0, 0, 255), 4)
                        cv2.rectangle(frame, (c2["x1"], c2["y1"]), (c2["x2"], c2["y2"]), (0, 0, 255), 4)
                        cv2.putText(frame, f"COLLISION! ({overlap_ratio*100:.0f}%)", (c1["x1"], c1["y1"] - 25),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        # สรุปสถานะแจ้งเตือนส่งกลับให้ Flask / Dashboard
        if is_climbing:
            status_text = "🚨 DANGER! WALL CLIMBING"
        elif is_collision:
            status_text = "🚨 DANGER! CAR COLLISION"
        else:
            status_text = "NORMAL"

        count_info = f"Cars: {len(self.tracked_car_ids)} | Persons: {person_count_current} (Total: {len(self.tracked_person_ids)})"
        cv2.putText(frame, count_info, (w - 480, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)

        return {
            "car_count": len(self.tracked_car_ids),
            "has_car": has_car,
            "outdoor_status": status_text,
            "outdoor_person_count": person_count_current,
            "outdoor_total_persons": len(self.tracked_person_ids),
            "outdoor_positions": outdoor_positions_3d,
            "outdoor_assets": self.assets_3d,
        }