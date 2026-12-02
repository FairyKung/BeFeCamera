import os
import cv2
import numpy as np

# ============================================================
# Homography Calibration - INDOOR
# สร้างเมทริกซ์แปลงพิกัดกล้อง 2D → ตำแหน่ง 3D ในโมเดล
# ============================================================

os.makedirs("calibrations", exist_ok=True)
save_path = "calibrations/homography_indoor.npy"

# กล้องภายใน (webcam โน้ตบุ๊ค = 0, ปรับตามที่ใช้จริง)
cam_id = 1

points_2d = []
points_3d = []

cap = cv2.VideoCapture(cam_id)


def click_event(event, x, y, flags, params):
    if event == cv2.EVENT_LBUTTONDOWN and len(points_2d) < 4:
        print(f"\n📍 [จุดที่ {len(points_2d)+1}/4] คลิกบนภาพ 2D: (X={x}, Y={y})")
        try:
            target_3d_x = float(input("   👉 ใส่พิกัด 3D แกน X (จากโมเดล Three.js): "))
            target_3d_z = float(input("   👉 ใส่พิกัด 3D แกน Z (จากโมเดล Three.js): "))
            points_2d.append([x, y])
            points_3d.append([target_3d_x, target_3d_z])
            print(f"✅ บันทึกจุดที่ {len(points_2d)} สำเร็จ!")
        except ValueError:
            print("❌ กรุณากรอกเฉพาะตัวเลขครับ")


cv2.namedWindow("Calibrate Homography - Indoor")
cv2.setMouseCallback("Calibrate Homography - Indoor", click_event)

print("=" * 60)
print("📸 วิธีทำ Homography Calibration ห้องภายใน (ต้องการ 4 จุด):")
print("1. เลือกพื้นที่สี่เหลี่ยมบนพื้นห้องจริง (เช่น มุมทางเดิน 4 มุม)")
print("2. คลิกมุมสี่เหลี่ยมเรียงวน เช่น บนซ้าย → บนขวา → ล่างขวา → ล่างซ้าย")
print("3. แต่ละจุดกรอกพิกัด X, Z ของจุดเดียวกันในโมเดล 3D")
print("4. คลิกครบ 4 จุด โปรแกรมจะคำนวณและเซฟอัตโนมัติ")
print("=" * 60)
print("\n💡 เคล็ดลับหาพิกัด 3D:")
print("   - ดูจากโมเดลห้องว่ามุมทางเดินอยู่ตำแหน่ง X, Z เท่าไหร่")
print("   - เช่น มุมหน้าซ้าย = (-3, 5), มุมหน้าขวา = (3, 5)")
print("   - มุมหลังซ้าย = (-3, -5), มุมหลังขวา = (3, -5)")
print("=" * 60)

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ ไม่สามารถดึงภาพจากกล้องได้ (เช็ค cam_id)")
        break

    # วาดจุดที่คลิกไปแล้ว
    for i, pt in enumerate(points_2d):
        cv2.circle(frame, (pt[0], pt[1]), 6, (0, 255, 0), -1)
        cv2.putText(frame, f"P{i+1}", (pt[0] + 10, pt[1] - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    # แสดงจำนวนจุดที่เก็บแล้ว
    cv2.putText(frame, f"Points: {len(points_2d)}/4", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

    cv2.imshow("Calibrate Homography - Indoor", frame)
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q') or len(points_2d) == 4:
        break

cap.release()
cv2.destroyAllWindows()

if len(points_2d) >= 4:
    pts_src = np.array(points_2d, dtype=np.float32)
    pts_dst = np.array(points_3d, dtype=np.float32)

    H_matrix, status = cv2.findHomography(pts_src, pts_dst, cv2.RANSAC, 5.0)

    np.save(save_path, H_matrix)
    print(f"\n🎉 บันทึก Homography Matrix ({len(points_2d)} จุด) เรียบร้อยที่ '{save_path}'")
    print("\nขั้นตอนถัดไป: แก้ detector.py ให้ใช้ predict_3d_pos() แทน pixel_to_3d()")
else:
    print("\n⚠️ จุดที่เก็บน้อยเกินไป (ต้องมีอย่างน้อย 4 จุด)")