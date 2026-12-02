# ============================================================
# config.py — ค่าตั้งต้นทั้งบ้าน แก้ที่นี่ที่เดียว
# ============================================================

# กล้อง
INDOOR_CAMERA  = 1      # 0 = webcam built-in
OUTDOOR_CAMERA = 1      # 1 = กล้องภายนอก

MODEL_PATH = "yolov8n.pt"

# Server
HOST = "0.0.0.0"
PORT = 9999

# 3D Models
MODEL_3D_FILE     = "Model1.glb"
PERSON_MODEL_FILE = "lego1.glb"      # ถ้ามีไฟล์ lego ด้วย ไม่งั้นลบ route นี้ออก

# ---- ห้องภายใน (indoor) ----
LOITERING_SEC       = 20
LOITERING_GRID      = 80
FALL_RATIO          = 1.3
FALL_CONFIRM_FRAMES = 8
FIGHTING_DISTANCE   = 120
FIGHTING_MIN_PEOPLE = 2

# ---- ห้องภายนอก (outdoor) ----
WALL_LINE_RATIO = 0.35   # เส้นแบ่งกำแพง (35% ของความกว้าง)
CAR_LINE_RATIO  = 0.60   # เส้นนับรถ (60% ของความสูง)

# ---- กลาง ----
COOLDOWN_SEC = 12

# เวลาทำการ
WORK_START = "07:00"
WORK_END   = "18:00"

# เส้นนับคนเข้า-ออก (top-down) — 50% ของความสูงภาพ
PEOPLE_LINE_RATIO = 0.8

SCENE_W = 6.0
SCENE_D = 28.0
SCENE_OFFSET_Z = 0.0
