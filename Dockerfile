FROM python:3.9-slim-bookworm

COPY libedgetpu1-std_16.0tf2.19.1-1.bookworm_arm64.deb /tmp/libedgetpu.deb

RUN apt-get update && apt-get install -y --no-install-recommends \
    libusb-1.0-0 /tmp/libedgetpu.deb \
    && rm -rf /var/lib/apt/lists/* /tmp/libedgetpu.deb

RUN pip install --no-cache-dir "numpy<2" "Pillow<10" tflite-runtime smbus2 \
    && pip install --no-cache-dir --extra-index-url https://google-coral.github.io/py-repo/ pycoral "numpy<2"
