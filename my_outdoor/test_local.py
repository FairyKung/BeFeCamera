import cv2
import winsound
import threading
import numpy as np
from ultralytics import YOLO

# 1. โหลดโมเดล YOLO
model = YOLO("yolov8n.pt")

# 2. เปิดกล้องโน้ตบุ๊ก (ปรับเป็น 0 หรือ 1 ตามอุปกรณ์ของคุณ)
cap = cv2.VideoCapture(0)

def play_beep_async():
    threading.Thread(target=winsound.Beep, args=(2000, 200), daemon=True).start()

# ตัวแปรสำหรับเก็บสะสม ID วัตถุที่ตรวจเจอ (นับไม่ซ้ำคัน/คน)
tracked_car_ids = set()
tracked_person_ids = set()

print("▶️ เริ่มเปิดกล้องทดสอบการตรวจจับ... (กด 'q' บนคีย์บอร์ดเพื่อเลิกรัน)")

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        print("❌ ไม่สามารถเปิดกล้องได้")
        break

    w = frame.shape[1]
    h = frame.shape[0]

    # กำหนดเส้นสมมติสำหรับทดสอบ
    wall_line_x = int(w * 0.35)  # เส้นกำแพง (แนวตั้ง)
    car_line_y = int(h * 0.6)    # เส้นตรวจรถ (แนวนอน)

    # รัน YOLO Tracking (ตรวจจับ คน + รถชนิดต่างๆ)
    results = model.track(frame, persist=True, show=False, classes=[0, 1, 2, 3, 5, 7])

    # วาดเส้นแจ้งเตือนลงบนภาพ
    cv2.line(frame, (wall_line_x, 0), (wall_line_x, h), (0, 0, 255), 2)   # เส้นกำแพงสีแดง
    cv2.line(frame, (wall_line_x, car_line_y), (w, car_line_y), (255, 0, 0), 2) # เส้นนับรถสีน้ำเงิน

    is_climbing = False
    is_collision = False
    cars_in_frame = []
    person_count_current = 0  # จำนวนคนในเฟรมปัจจุบัน

    if results[0].boxes.id is not None:
        class_ids = results[0].boxes.cls.cpu().numpy().astype(int)
        boxes = results[0].boxes.xyxy.cpu().numpy()
        track_ids = results[0].boxes.id.cpu().numpy().astype(int)

        for box, class_id, track_id in zip(boxes, class_ids, track_ids):
            x1, y1, x2, y2 = box
            cx = int((x1 + x2) / 2)
            cy = int(y2)

            # 👤 ตรวจจับคน (Class 0)
            if class_id == 0:
                person_count_current += 1
                tracked_person_ids.add(track_id)

                if cx < wall_line_x:
                    is_climbing = True
                    cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 0, 255), 3)
                    cv2.putText(frame, "PERSON (CLIMBING)", (int(x1), int(y1)-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
                else:
                    cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                    cv2.putText(frame, f"PERSON ID:{track_id}", (int(x1), int(y1)-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            # 🚗 ตรวจจับรถยนต์ (Class 1, 2, 3, 5, 7)
            elif class_id in [1, 2, 3, 5, 7]:
                # ตรวจว่าข้ามเส้นนับรถสะสมหรือไม่
                if cx > wall_line_x and cy > car_line_y:
                    if track_id not in tracked_car_ids:
                        tracked_car_ids.add(track_id)
                        play_beep_async()

                cars_in_frame.append({
                    'id': track_id,
                    'x1': int(x1), 'y1': int(y1), 'x2': int(x2), 'y2': int(y2)
                })

                cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (255, 255, 0), 2)
                cv2.putText(frame, f"CAR ID:{track_id}", (int(x1), int(y1)-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)

        # 💥 ตรวจสอบการชนกันของรถ (คำนวณอัตราส่วนการทับซ้อน Overlap Ratio)
        num_cars = len(cars_in_frame)
        for i in range(num_cars):
            for j in range(i + 1, num_cars):
                c1 = cars_in_frame[i]
                c2 = cars_in_frame[j]

                # คำนวณพื้นที่ทับซ้อน
                ix1, iy1 = max(c1['x1'], c2['x1']), max(c1['y1'], c2['y1'])
                ix2, iy2 = min(c1['x2'], c2['x2']), min(c1['y2'], c2['y2'])
                overlap_area = max(0, ix2 - ix1) * max(0, iy2 - iy1)

                # คำนวณพื้นที่กล่องของแต่ละคัน
                area_c1 = (c1['x2'] - c1['x1']) * (c1['y2'] - c1['y1'])
                area_c2 = (c2['x2'] - c2['x1']) * (c2['y2'] - c2['y1'])
                min_area = min(area_c1, area_c2)

                overlap_ratio = (overlap_area / min_area) if min_area > 0 else 0

                # 💡 เงื่อนไข: ต้องทับซ้อนกันเกิน 25% (0.25) ถึงจะนับว่าชนกันจริง
                if overlap_ratio > 0.25:
                    is_collision = True
                    cv2.rectangle(frame, (c1['x1'], c1['y1']), (c1['x2'], c1['y2']), (0, 0, 255), 4)
                    cv2.rectangle(frame, (c2['x1'], c2['y1']), (c2['x2'], c2['y2']), (0, 0, 255), 4)
                    cv2.putText(frame, f"COLLISION! ({overlap_ratio*100:.0f}%)", (c1['x1'], c1['y1'] - 25),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    # 🚨 สรุปสถานะขึ้นบนหน้าจอ OpenCV (ใช้ [ALERT] แทนอิโมจิแก้ปัญหาสัญลักษณ์ ????)
    if is_climbing:
        status_text = "[ALERT] DANGER! WALL CLIMBING"
        status_color = (0, 0, 255)
        play_beep_async()
    elif is_collision:
        status_text = "[ALERT] DANGER! CAR COLLISION"
        status_color = (0, 0, 255)
        play_beep_async()
    else:
        status_text = "STATUS: NORMAL"
        status_color = (0, 255, 0)

    # วาดแถบป้ายสถานะด้านบน
    cv2.rectangle(frame, (0, 0), (w, 60), (30, 30, 30), -1)
    cv2.putText(frame, status_text, (15, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)

    # แสดงจำนวนรถสะสม และจำนวนคนในปัจจุบัน (พร้อมยอดรวมสะสม)
    count_info = f"Cars: {len(tracked_car_ids)} | Persons: {person_count_current} (Total: {len(tracked_person_ids)})"
    cv2.putText(frame, count_info, (w - 480, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)

    # แสดงผลภาพสด
    cv2.imshow("CCTV Detection Test", frame)

    # กด 'q' เพื่อออกจากโปรแกรม
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()