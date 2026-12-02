INDOOR_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>กล้องวงจรปิด 3D ภายในอาคาร</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Segoe UI', sans-serif;
            background: #0d0d0d;
            color: white;
            display: flex;
            height: 100vh;
            overflow: hidden;
        }

        /* ===== ซ้าย: กล้อง + status ===== */
        #left {
            width: 340px;
            min-width: 300px;
            display: flex;
            flex-direction: column;
            background: #141414;
            border-right: 1px solid #2a2a2a;
        }

        /* กล้อง */
        #cam-box {
            padding: 14px 14px 10px;
            border-bottom: 1px solid #2a2a2a;
        }
        #cam-header {
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 10px;
        }
        #cam-header .dot {
            width: 8px; height: 8px;
            border-radius: 50%;
            background: #00ffcc;
            box-shadow: 0 0 6px #00ffcc;
            animation: pulse 1.5s infinite;
        }
        @keyframes pulse { 50% { opacity: 0.3; } }
        #cam-header span {
            font-size: 13px;
            font-weight: 600;
            color: #00ffcc;
            letter-spacing: .04em;
        }
        #cam-feed {
            width: 100%;
            border-radius: 6px;
            background: #000;
            display: block;
        }

        /* status */
        #status-box {
            padding: 14px;
            display: flex;
            flex-direction: column;
            gap: 10px;
            flex: 1;
            overflow-y: auto;
        }
        .section-title {
            font-size: 13px;
            font-weight: 600;
            color: #00ffcc;
            display: flex;
            align-items: center;
            gap: 6px;
            margin-bottom: 8px;
        }
        .info-row {
            display: flex;
            justify-content: space-between;
            font-size: 13px;
            color: #aaa;
            margin-bottom: 4px;
        }
        .info-val {
            font-weight: 700;
            color: #ffff00;
        }
        .status-normal { color: #33ff33; font-weight: 700; }
        .status-danger { color: #ff3333; font-weight: 700; animation: blink .8s infinite; }
        @keyframes blink { 50%{ opacity:.3 } }

        /* behavior badges */
        #behavior-wrap { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 6px; }
        .badge {
            font-size: 11px;
            padding: 3px 10px;
            border-radius: 20px;
            font-weight: 600;
        }
        .badge-ok     { background: #0d3d1e; color: #33ff99; border: 1px solid #1a6b38; }
        .badge-loit   { background: #3d2600; color: #ffaa33; border: 1px solid #6b4200; }
        .badge-fall   { background: #3d0f00; color: #ff6633; border: 1px solid #6b1a00; }
        .badge-fight  { background: #1e0033; color: #cc66ff; border: 1px solid #440066; }

        /* divider */
        .divider { border: none; border-top: 1px solid #2a2a2a; margin: 4px 0; }

        /* alert log */
        #alert-log-wrap {
            flex: 1;
            overflow-y: auto;
            background: #0d0d0d;
            border-radius: 6px;
            padding: 8px;
            min-height: 80px;
        }
        .alert-item {
            font-size: 11.5px;
            color: #ff9999;
            padding: 3px 0;
            border-bottom: 1px solid #1a1a1a;
            line-height: 1.5;
        }
        .alert-time { color: #555; margin-right: 4px; }

        /* ===== ขวา: 3D ===== */
        #right { flex: 1; position: relative; }
        #container3d { width: 100%; height: 100%; }
        #label3d {
            position: absolute;
            top: 14px; left: 14px;
            font-size: 12px;
            color: #444;
            letter-spacing: .06em;
            text-transform: uppercase;
            pointer-events: none;
        }
    </style>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js"></script>
</head>
<body>

<!-- ===== ซ้าย ===== -->
<div id="left">

    <!-- กล้อง -->
    <div id="cam-box">
        <div id="cam-header">
            <div class="dot"></div>
            <span>📷 กล้องวงจรปิด Indoor (2D)</span>
        </div>
        <img id="cam-feed" src="/video_indoor">
    </div>

    <!-- status -->
    <div id="status-box">

        <!-- ข้อมูล real-time -->
        <div>
            <div class="section-title">📊 ข้อมูลสถานะ Real-time</div>
            <div class="info-row">
    <span>สถานะเวลา</span>
    <span id="time-status" class="info-val">-</span>
</div>
            <div class="info-row">
                <span>จำนวนคนในพื้นที่</span>
                <span class="info-val"><span id="person-count">0</span> คน</span>
            </div>
            <div class="info-row">
    <span>คนเข้า</span>
    <span class="info-val" style="color:#33ff99;"><span id="enter-count">0</span> คน</span>
</div>
<div class="info-row">
    <span>คนออก</span>
    <span class="info-val" style="color:#ff9933;"><span id="exit-count">0</span> คน</span>
</div>

            <div class="info-row">
                <span>สถานะความปลอดภัย</span>
                <span id="status-text" class="status-normal">NORMAL</span>
            </div>
        </div>

        <hr class="divider">

        <!-- พฤติกรรมที่ตรวจพบ -->
        <div>
            <div class="section-title">🔍 พฤติกรรมที่ตรวจพบ</div>
            <div id="behavior-wrap">
                <span class="badge badge-ok">✅ ปกติ</span>
            </div>
        </div>

        <hr class="divider">

        <!-- alert log -->
        <div style="display:flex;flex-direction:column;flex:1;min-height:0;">
            <div class="section-title">⚠️ Alert Log</div>
            <div id="alert-log-wrap">
                <p style="color:#333;font-size:11px;">ยังไม่มีการแจ้งเตือน</p>
            </div>
        </div>

    </div>
</div>

<!-- ===== ขวา: 3D ===== -->
<div id="right">
    <div id="label3d">Digital Twin — Indoor 3D</div>
    <div id="container3d"></div>
</div>

<script>
// ===== Three.js setup =====
const container = document.getElementById('container3d');
const scene     = new THREE.Scene();
scene.background = new THREE.Color(0x0d0d0d);

const cam3d = new THREE.PerspectiveCamera(45, container.clientWidth / container.clientHeight, 0.1, 1000);
cam3d.position.set(0, 4, 3);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(container.clientWidth, container.clientHeight);
container.appendChild(renderer.domElement);

window.addEventListener('resize', () => {
    cam3d.aspect = container.clientWidth / container.clientHeight;
    cam3d.updateProjectionMatrix();
    renderer.setSize(container.clientWidth, container.clientHeight);
});

const controls = new THREE.OrbitControls(cam3d, renderer.domElement);
controls.enableDamping = true;
controls.target.set(0, 1, -4);
controls.update();

scene.add(new THREE.AmbientLight(0xffffff, 1.2));
const dir = new THREE.DirectionalLight(0xffffff, 1.0);
dir.position.set(5, 10, 5);
scene.add(dir);

// โหลด 3D models
const loader = new THREE.GLTFLoader();
loader.load('/model_3d', g => {
    const model = g.scene;
    model.scale.set(0.05, 0.05, 0.05);
    model.position.set(0, 0, 0);
    scene.add(model);
});

// สร้างโมเดลคนจาก geometry ไม่ต้องพึ่งไฟล์ .glb
// Map เก็บโมเดลคนแต่ละคน { tid -> THREE.Group }
const personModels = {};

// โหลด lego.glb เก็บเป็นต้นแบบไว้ clone
let legoTemplate = null;
loader.load('/person_model_real', g => {
    legoTemplate = g.scene;
});

function createPersonModel() {
    if (legoTemplate) {
        const clone = legoTemplate.clone();
        clone.scale.set(0.07, 0.07, 0.07);   // ปรับขนาดตามต้องการ
        return clone;
    }
    // fallback ถ้า lego ยังโหลดไม่เสร็จ ใช้ทรงกระบอกชั่วคราว
    const group = new THREE.Group();
    const body = new THREE.Mesh(
        new THREE.CylinderGeometry(0.15, 0.15, 0.5, 8),
        new THREE.MeshStandardMaterial({ color: 0x2196F3 })
    );
    body.position.set(0, 0.55, 0);
    group.add(body);
    return group;
}

// ===== Poll status ทุก 200ms =====
const alertLog = [];

setInterval(() => {
    fetch('/get_status_data').then(r => r.json()).then(data => {

        // จำนวนคน
        document.getElementById('person-count').innerText = data.person_count;
        // นับคนเข้า-ออก
if (data.people_flow) {
    document.getElementById('enter-count').innerText  = data.people_flow.enter;
    document.getElementById('exit-count').innerText   = data.people_flow.exit;
}
        // แสดงสถานะเวลาทำการ
const timeEl = document.getElementById('time-status');
if (timeEl) timeEl.innerText = data.time_status || '';

        // สถานะ
        const stEl = document.getElementById('status-text');
        const isNormal = data.indoor_status === 'NORMAL';
        stEl.innerText   = data.indoor_status;
        stEl.className   = isNormal ? 'status-normal' : 'status-danger';

        // behavior badges
        const bWrap = document.getElementById('behavior-wrap');
        const behaviors = data.indoor_behaviors || [];
        if (behaviors.length === 0) {
            bWrap.innerHTML = '<span class="badge badge-ok">✅ ปกติ</span>';
        } else {
            bWrap.innerHTML = behaviors.map(b => {
                let cls = 'badge-fight';
                if (b.includes('LOIT'))   cls = 'badge-loit';
                if (b.includes('FALL'))   cls = 'badge-fall';
                return `<span class="badge ${cls}">${b}</span>`;
            }).join('');
        }

        // 3D person
const activeTids = new Set();

(data.person_positions || []).forEach(p => {
    activeTids.add(p.tid);

    // สร้างโมเดลใหม่ถ้ายังไม่มี
    if (!personModels[p.tid]) {
        const m = createPersonModel();
        m.position.set(p.x, 0, p.z);
        scene.add(m);
        personModels[p.tid] = { mesh: m, targetX: p.x, targetZ: p.z };
    }

    // อัพเดท target
    personModels[p.tid].targetX = p.x;
    personModels[p.tid].targetZ = p.z;
});

// ลบโมเดลคนที่หายไปจากภาพ
Object.keys(personModels).forEach(tid => {
    if (!activeTids.has(parseInt(tid))) {
        scene.remove(personModels[tid].mesh);
        delete personModels[tid];
    }
});
        // alert log
        if (behaviors.length > 0) {
            const now  = new Date();
            const time = now.toLocaleTimeString('th-TH');
            behaviors.forEach(b => {
                alertLog.unshift({ time, text: b });
            });
            if (alertLog.length > 30) alertLog.length = 30;
        }

        const logEl = document.getElementById('alert-log-wrap');
        if (alertLog.length === 0) {
            logEl.innerHTML = '<p style="color:#333;font-size:11px;">ยังไม่มีการแจ้งเตือน</p>';
        } else {
            logEl.innerHTML = alertLog.map(l =>
                `<p class="alert-item"><span class="alert-time">[${l.time}]</span>${l.text}</p>`
            ).join('');
        }
    });
}, 200);

// ===== Animation loop =====
function animate() {
    requestAnimationFrame(animate);
    controls.update();

    // lerp โมเดลคนไปยังตำแหน่งจริงแบบ smooth
    Object.values(personModels).forEach(p => {
    p.mesh.position.x += (p.targetX - p.mesh.position.x) * 0.1;
    p.mesh.position.z += (p.targetZ - p.mesh.position.z) * 0.1;
});

    renderer.render(scene, cam3d);
}
animate();
</script>
</body>
</html>
"""

# template รวม (ใช้ใน house/server/app.py)
HTML_TEMPLATE = INDOOR_TEMPLATE