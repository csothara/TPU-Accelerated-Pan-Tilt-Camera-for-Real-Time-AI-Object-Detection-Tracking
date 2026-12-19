# TPU-Accelerated-Pan-Tilt-Camera-for-Real-Time-AI-Object-Detection-Tracking
Object-tracking camera on a Radxa ROCK 4SE: SSD MobileNet v2 (COCO) detection
accelerated by a Coral Edge TPU (PCIe), proportional control of two servos
through a PCA9685 (I2C), MJPEG video stream and browser-based controls.

A shout-out to my friend and also brother from Sweden, a cybersecurity expert, who gifted me the single board computer Radxa Rock 4SE and the Google Coral M.2 Accelerator simple Edge TPU which I'm using in this project and who also helped me setting up the SBC and got me into ssh.

<img width="720" height="540" alt="IMG_7193" src="https://github.com/user-attachments/assets/6aed220e-bb06-44d3-8866-8da46a1877eb" />
demo: https://drive.google.com/file/d/1LmoKRl1RxfBXq_UY-jjVpwGcYLiJmucv/view

## How it works
1. GStreamer captures `/dev/video0` (NV12 1280x720), converts it to RGB 640x360
   and writes raw frames to stdout.
2. `detect.py` (running in Docker) reads the frames, runs detection on the
   Coral (threshold 0.5, about 11 FPS) and computes the error (ex, ey) between
   the selected object and the image center, normalized to [-1, 1].
3. A proportional controller (KP = 15, dead zone 0.05) drives the pan
   (channel 0) and tilt (channel 1) servos on the PCA9685, limited to 20-160°.
4. The annotated video is served as MJPEG on port 8080.


## Hardware
- Radxa ROCK 4SE (Debian 12, kernel 6.1.115-8-rk2501)
- Coral M.2 Accelerator (B+M key, single Edge TPU), PCIe (`/dev/apex_0`, `gasket-dkms` driver)
- CSI camera (`/dev/video0`)
- PCA9685 (I2C bus 7, address 0x40) and 2 servos
- Device tree overlays: `rk3399-i2c7`, `rock-4-rpi-camera-v2`
  (see `docs/hardware.md`)

## Installation
1. Install the Coral PCIe driver (`gasket-dkms`) and Docker.
2. Download the following files into the project folder:
   - `libedgetpu1-std_16.0tf2.19.1-1.bookworm_arm64.deb`
   - `ssd_mobilenet_v2_coco_quant_postprocess_edgetpu.tflite`
   - `coco_labels.txt`

   Models are available at https://coral.ai/models/
3. Build the image:
   ```
   sudo docker build -t coral-test .
   ```

## Usage

```
./run.sh
```
Then open `http://<board-ip>:8080` in a browser.

| Key | Action |
|-----|--------|
| C | next class (among those currently visible) |
| O | next object within the selected class |
| T | servo tracking on / off |

Color code: green = tracked object, red = same class, gray = other objects.

## Tuning

Constants at the top of `detect.py`: `KP_PAN`, `KP_TILT` (gains), `SIGN_PAN`,
`SIGN_TILT` (direction), `DEADZONE`, `ANG_MIN`, `ANG_MAX`.

## Limitations
- About 11 FPS, limited by color conversion and JPEG encoding in Python.
- One tracked target at a time.

## License

MIT
