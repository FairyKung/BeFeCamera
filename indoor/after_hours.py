import json
import os
from datetime import datetime

# path ไปไฟล์ JSON (อยู่ที่ root ของโปรเจค)
_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_HOURS_FILE = os.path.join(_BASE, "building_hours.json")


def _load_hours() -> dict:
    """
    โหลดข้อมูลเวลาทำการจากไฟล์ JSON
    (อนาคตเปลี่ยนตรงนี้เป็น query DB ได้เลย)
    """
    try:
        with open(_HOURS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        active = data["active_building"]
        return data["buildings"][active]
    except Exception as e:
        print(f"⚠️ โหลด building_hours.json ไม่ได้: {e}")
        # ค่า default ถ้าอ่านไฟล์ไม่ได้
        return {"work_start": "07:00", "work_end": "18:00", "holidays": []}


def is_after_hours() -> bool:
    """คืน True ถ้าอยู่นอกเวลาทำการ (รวมวันหยุด)"""
    cfg = _load_hours()
    now = datetime.now()

    # เช็ควันหยุดก่อน — ถ้าตรงวันหยุด = นอกเวลาทั้งวัน
    today = now.strftime("%Y-%m-%d")
    if today in cfg.get("holidays", []):
        return True

    # เช็คช่วงเวลาทำการ
    now_t  = now.time()
    start  = datetime.strptime(cfg["work_start"], "%H:%M").time()
    end    = datetime.strptime(cfg["work_end"],   "%H:%M").time()
    return not (start <= now_t <= end)


def check(person_count: int) -> bool:
    """คืน True ถ้าเจอคนนอกเวลาทำการ"""
    return is_after_hours() and person_count > 0


def get_time_status() -> str:
    """คืนข้อความสถานะเวลา สำหรับแสดงบน dashboard"""
    cfg = _load_hours()
    today = datetime.now().strftime("%Y-%m-%d")

    if today in cfg.get("holidays", []):
        return f"🔴 วันหยุด — นอกเวลาทำการ"
    if is_after_hours():
        return f"🔴 นอกเวลาทำการ ({cfg['work_start']}-{cfg['work_end']})"
    return f"🟢 ในเวลาทำการ ({cfg['work_start']}-{cfg['work_end']})"