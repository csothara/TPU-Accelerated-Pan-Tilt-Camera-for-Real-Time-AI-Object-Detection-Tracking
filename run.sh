#!/usr/bin/env bash
# Run the GStreamer capture and the Coral detection in Docker.
# Usage: ./run.sh   (then open http://<board-ip>:8080 in a browser)
set -euo pipefail

gst-launch-1.0 -q v4l2src device=/dev/video0 \
  ! video/x-raw,format=NV12,width=1280,height=720 \
  ! videoconvert ! videoscale \
  ! video/x-raw,format=RGB,width=640,height=360 \
  ! fdsink fd=1 \
| sudo docker run --rm -i --network host \
    --device /dev/apex_0:/dev/apex_0 \
    --device /dev/i2c-7:/dev/i2c-7 \
    -v "$(pwd)":/app -w /app \
    coral-test python -u detect.py
