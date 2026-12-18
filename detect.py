import sys, time, threading
import smbus2 as smbus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from PIL import Image, ImageDraw
from pycoral.utils.edgetpu import make_interpreter
from pycoral.utils.dataset import read_label_file
from pycoral.adapters import common, detect

W, H = 640, 360
FRAME_SIZE = W * H * 3
THRESHOLD = 0.5

labels = read_label_file("coco_labels.txt")
interpreter = make_interpreter("ssd_mobilenet_v2_coco_quant_postprocess_edgetpu.tflite")
interpreter.allocate_tensors()

# --- Servos PCA9685 ---
class Servos:
    ADDR = 0x40
    def __init__(self, bus_num=7):
        self.bus = smbus.SMBus(bus_num)
        self._w(0x00, 0x10)      # sleep
        self._w(0xFE, 121)       # prescale ~50 Hz
        self._w(0x00, 0x20)
        time.sleep(0.01)
        self._w(0x00, 0xA0)
    def _w(self, reg, val):
        self.bus.write_byte_data(self.ADDR, reg, val)
    def set_angle(self, ch, angle):
        us = 600 + (angle / 180.0) * 1800
        ticks = int(us * 4096 / 20000)
        base = 0x06 + 4 * ch
        self._w(base, 0); self._w(base + 1, 0)
        self._w(base + 2, ticks & 0xFF); self._w(base + 3, ticks >> 8)

PAN, TILT = 0, 1
KP_PAN, KP_TILT = 15.0, 15.0        # degrees for each 'error unit'(ex, ey)
SIGN_PAN, SIGN_TILT = -1, -1   #flip sign if P control inverted
DEADZONE = 0.05
ANG_MIN, ANG_MAX = 20, 160
TRACKING = True        # false: freeze servos

servos = Servos(7)
pan_angle = tilt_angle = 90.0
servos.set_angle(PAN, pan_angle)
servos.set_angle(TILT, tilt_angle)

# class and object selection
state_lock = threading.Lock()
sel_class = None      # None: all classes
obj_idx = 0
cls_request = 0       # nmbr ofinput 'C' in queue
obj_request = 0       # 'O'

PAGE = b"""<html><body style="margin:0;background:#111;color:#ddd;font-family:sans-serif">
<img src="/stream" style="width:100%">
<p>C = next class &nbsp; O = next object &nbsp; T = tracking on/off</p>
<script>
document.addEventListener('keydown', e => {
  const k = e.key.toLowerCase();
  if (k === 'c') fetch('/cls');
  if (k === 'o') fetch('/obj');
  if (k === 't') fetch('/track');
});
</script></body></html>"""

 #MJPEG server+ commands
latest = None
cond = threading.Condition()

class Handler(BaseHTTPRequestHandler):
    def _ok(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        global cls_request, obj_request, TRACKING
        if self.path == "/track":
            TRACKING = not TRACKING
            return self._ok()
        if self.path == "/cls":
            with state_lock:
                cls_request += 1
            return self._ok()
        if self.path == "/obj":
            with state_lock:
                obj_request += 1
            return self._ok()
        if self.path in ("/", "/index.html"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(PAGE)))
            self.end_headers()
            self.wfile.write(PAGE)
            return
        # /stream : flux MJPEG
        self.send_response(200)
        self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
        self.end_headers()
        try:
            while True:
                with cond:
                    cond.wait()
                    jpg = latest
                self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n" % len(jpg))
                self.wfile.write(jpg)
                self.wfile.write(b"\r\n")
        except (BrokenPipeError, ConnectionResetError):
            pass

    def log_message(self, *args):
        pass

threading.Thread(target=ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever,
                 daemon=True).start()
print("Control page: http://<board-ip>:8080/", file=sys.stderr)

#-------------------------main loop
stdin = sys.stdin.buffer
t0, n = time.time(), 0
ex = ey = None
while True:
    data = stdin.read(FRAME_SIZE)
    if len(data) < FRAME_SIZE:
        break
    image = Image.frombytes("RGB", (W, H), data).rotate(180)

    _, scale = common.set_resized_input(
        interpreter, image.size, lambda s: image.resize(s, Image.BILINEAR))
    interpreter.invoke()
    all_objs = detect.get_objects(interpreter, THRESHOLD, scale)

    # classes detected in current image
    present = sorted({labels.get(o.id, str(o.id)) for o in all_objs})
#    options = [None] + present          # None:all
    options = [None] + sorted(set(present) | ({sel_class} if sel_class else set()))          
    with state_lock:
        nc, no = cls_request, obj_request
        cls_request = obj_request = 0

        #if no objects of the selected class is detected, select all classes
#        if sel_class is not None and sel_class not in present:
#            sel_class = None
#            obj_idx = 0

        for _ in range(nc):
            i = options.index(sel_class) if sel_class in options else 0
            sel_class = options[(i + 1) % len(options)]
            obj_idx = 0
        obj_idx += no
        cur_class, oi = sel_class, obj_idx

    if cur_class is not None:
        objs = [o for o in all_objs if labels.get(o.id, str(o.id)) == cur_class]
    else:
        objs = list(all_objs)
    class_name = cur_class or "all"

    #sort left-to-right for predictible object selection
    objs.sort(key=lambda o: o.bbox.xmin)
    best = objs[oi % len(objs)] if objs else None

    draw = ImageDraw.Draw(image)
    for o in all_objs:
        b = o.bbox
        if o is best:
            color, w = "lime", 3
        elif o in objs:
            color, w = "red", 2
        else:
            color, w = "gray", 1
        draw.rectangle([b.xmin, b.ymin, b.xmax, b.ymax], outline=color, width=w)
        draw.text((b.xmin + 3, b.ymin + 3), f"{labels.get(o.id, o.id)} {o.score:.2f}", fill=color)
    idx_txt = f" ({oi % len(objs) + 1}/{len(objs)})" if objs else ""
    draw.text((5, 5), f"class: {class_name}{idx_txt}", fill="yellow")
    draw.text((5, 20), "visible: " + ", ".join(present) if present else "visible: -", fill="yellow")

    # error to [-1, 1] , of selected object
    if best:
        cx = (best.bbox.xmin + best.bbox.xmax) / 2
        cy = (best.bbox.ymin + best.bbox.ymax) / 2
        ex, ey = (cx - W / 2) / (W / 2), (cy - H / 2) / (H / 2)
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill="lime")
    else:
        ex = ey = None
    draw.line([W/2 - 10, H/2, W/2 + 10, H/2], fill="white")
    draw.line([W/2, H/2 - 10, W/2, H/2 + 10], fill="white")

    # 2 Proportionnal controls
    if TRACKING and ex is not None:
        if abs(ex) > DEADZONE:
            pan_angle += SIGN_PAN * KP_PAN * ex
        if abs(ey) > DEADZONE:
            tilt_angle += SIGN_TILT * KP_TILT * ey
        pan_angle = max(ANG_MIN, min(ANG_MAX, pan_angle))
        tilt_angle = max(ANG_MIN, min(ANG_MAX, tilt_angle))
        servos.set_angle(PAN, pan_angle)
        servos.set_angle(TILT, tilt_angle)

    draw.text((5, 35), f"tracking: {'ON' if TRACKING else 'OFF'}  pan={pan_angle:.0f} tilt={tilt_angle:.0f}", fill="yellow")

    buf = BytesIO()
    image.save(buf, format="JPEG", quality=80)
    with cond:
        latest = buf.getvalue()
        cond.notify_all()

    n += 1
    if time.time() - t0 >= 2:
        err = f"ex={ex:+.2f} ey={ey:+.2f}" if ex is not None else "no target"
        print(f"{n / (time.time() - t0):.1f} FPS | {class_name} | {len(objs)} object(s) | {err}", file=sys.stderr)
        t0, n = time.time(), 0
