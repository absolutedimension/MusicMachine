#!/bin/bash
# Script to verify NVENC is available inside the running container

CONTAINER_NAME="blender_streamer"

echo "Checking for H.264 NVENC encoder in container '$CONTAINER_NAME'..."

if docker exec $CONTAINER_NAME ffmpeg -encoders 2>/dev/null | grep -q "h264_nvenc"; then
  echo "[SUCCESS] h264_nvenc found!"
  docker exec $CONTAINER_NAME ffmpeg -encoders 2>/dev/null | grep "h264_nvenc"
else
  echo "[FAILURE] h264_nvenc NOT found. Check --gpus all flag or FFmpeg build."
  exit 1
fi
