# Lingkungan build & test reproducible untuk robot-microbit
FROM python:3.11-slim

WORKDIR /workspace

COPY firmware/ ./firmware/
COPY ros2_ws/ ./ros2_ws/
COPY release-manifest.yaml ./

RUN pip install --no-cache-dir pytest pyyaml

CMD ["pytest", "-v", "firmware/tests"]
