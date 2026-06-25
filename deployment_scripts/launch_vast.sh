#!/bin/bash
# Script to launch the container on a Vast.ai or generic GPU Docker host

# 1. Pull the image (assuming you pushed it to a registry)
# docker pull youruser/blender-avatar-streamer:latest

# 2. Run with GPU support
# --gpus all is critical for NVENC access
# --network host might be needed for WebRTC UDP ports range, or expose specific ports
# We map 8080 for signaling. WebRTC usually needs a UDP range (e.g. 50000-50100)
# Ideally, use --net=host for WebRTC ease
echo "Launching Blender Avatar Container..."

docker run -d \
  --name blender_streamer \
  --gpus all \
  --restart unless-stopped \
  --network host \
  blender-avatar-streamer:latest

echo "Container launched. Logs:"
docker logs -f blender_streamer
