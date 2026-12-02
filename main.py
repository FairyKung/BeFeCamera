"""
main.py — บ้าน
รันไฟล์เดียว ดึงทุกห้องและเฟอร์นิเจอร์ทำงานพร้อมกัน

โครงสร้าง:
    บ้าน (main.py)
    ├── ห้องภายใน   (indoor/)
    │   ├── loitering.py   — ตรวจอยู่นานผิดปกติ
    │   ├── falling.py     — ตรวจล้ม
    │   └── fighting.py    — ตรวจทะเลาะวิวาท
    ├── ห้องภายนอก  (outdoor/)
    │   ├── wall_climbing.py — ตรวจปีนกำแพง
    │   └── car_counter.py   — นับรถ
    ├── ห้องกลาง    (core/)
    │   ├── detector.py    — AI inference loop (indoor + outdoor)
    │   └── alert.py       — cooldown + เสียงเตือน
    └── ห้องเซิร์ฟเวอร์ (server/)
        ├── app.py         — Flask routes
        └── template.py    — HTML dashboard
"""

import config
from server.app import app

if __name__ == "__main__":
    print("=" * 50)
    print("🏠  CCTV Digital Twin — บ้านเริ่มทำงาน")
    print("=" * 50)
    print(f"  📷 กล้องภายใน  : {config.INDOOR_CAMERA}")
    print(f"  📷 กล้องภายนอก : {config.OUTDOOR_CAMERA}")
    print(f"  🌐 Dashboard    : http://localhost:{config.PORT}")
    print(f"  ⏱  Loitering   : {config.LOITERING_SEC} วินาที")
    print(f"  📏 Fighting dist: {config.FIGHTING_DISTANCE} px")
    print("=" * 50)
    app.run(host=config.HOST, port=config.PORT, debug=False)
