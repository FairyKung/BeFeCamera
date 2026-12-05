import os
import cv2
import numpy as np

# สร้างโฟลเดอร์เก็บ calibrations
os.makedirs("calibrations", exist_ok=True)
save_path = "calibrations/homography_outdoor.npy"

# พอร์ตกล้องของคุณ (ปรับเลข 0 หรือ 1 ตามที่ใช้)
cam_id = 1 

points_2d = []
points_3d = []

cap = cv2.VideoCapture(cam_id)

def click_event(event, x, y, flags, params):
    if event == cv2.EVENT_LBUTTONDOWN and len(points_2d) < 4:
        print(f"\n📍 [จุดที่ {len(points_2d)+1}/4] คลิกบนภาพ 2D: (X={x}, Y={y})")
        try:
            target_3d_x = float(input("   👉 ใส่พิกัด 3D แกน X (จาก Three.js): "))
            target_3d_z = float(input("   👉 ใส่พิกัด 3D แกน Z (จาก Three.js): "))
            points_2d.append([x, y])
            points_3d.append([target_3d_x, target_3d_z])
            print(f"✅ บันทึกจุดที่ {len(points_2d)} สำเร็จ!")
        except ValueError:
            print("❌ กรุณากรอกเฉพาะตัวเลขครับ")

cv2.namedWindow("Calibrate Homography - Outdoor")
cv2.setMouseCallback("Calibrate Homography - Outdoor", click_event)

print("=" * 60)
print("📸 วิธีทำ Homography Calibration (ต้องการทั้งหมด 4 จุด):")
print("1. เลือกลักษณะพื้นที่ที่เป็นสี่เหลี่ยมบนพื้นจริง (เช่น ช่องจอดรถ หรือ พื้นสนามหญ้า)")
print("2. คลิกมุมสี่เหลี่ยมเรียงวนเป็นวงกลม (เช่น บนซ้าย -> บนขวา -> ล่างขวา -> ล่างซ้าย)")
print("3. แต่ละจุด ให้กรอกพิกัด X, Z ของจุดเดียวกันนั้นใน โมเดล 3D (Three.js)")
print("4. เมื่อคลิกครบ 4 จุด โปรแกรมจะคำนวณ Matrix และเซฟให้อัตโนมัติ")
print("=" * 60)

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ ไม่สามารถดึงภาพจากกล้องได้")
        break

    # วาดจุดและหมายเลขกำกับบนหน้าจอ
    for i, pt in enumerate(points_2d):
        cv2.circle(frame, (pt[0], pt[1]), 6, (0, 255, 0), -1)
        cv2.putText(frame, f"P{i+1}", (pt[0] + 10, pt[1] - 10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    cv2.imshow("Calibrate Homography - Outdoor", frame)
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q') or len(points_2d) == 4:
        break

cap.release()
cv2.destroyAllWindows()

if len(points_2d) >= 4:
    pts_src = np.array(points_2d, dtype=np.float32)
    pts_dst = np.array(points_3d, dtype=np.float32)

    # ใช้ RANSAC คำนวณถัวเฉลี่ยความคลาดเคลื่อนเมื่อมีจุดมากกว่า 4 จุด
    H_matrix, status = cv2.findHomography(pts_src, pts_dst, cv2.RANSAC, 5.0)
    
    np.save(save_path, H_matrix)
    print(f"\n🎉 บันทึก Homography Matrix ({len(points_2d)} จุด) เรียบร้อยที่ '{save_path}'")
else:
    print("\n⚠️ จุดที่เก็บบันทึกน้อยเกินไป (ต้องมีอย่างน้อย 4 จุดขึ้นไป)")