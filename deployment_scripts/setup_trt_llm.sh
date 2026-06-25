#!/bin/bash

# setup_trt_llm.sh
# Automates the setup of Llama 3 8B with TensorRT-LLM on a Vast.ai instance (Ubuntu/CUDA image).
# Usage: ./setup_trt_llm.sh <HUGGING_FACE_TOKEN>

set -e

HF_TOKEN=$1

if [ -z "$HF_TOKEN" ]; then
    echo "Error: Hugging Face Token is required."
    echo "Usage: ./setup_trt_llm.sh <HUGGING_FACE_TOKEN>"
    exit 1
fi

echo ">>> Starting TensorRT-LLM Setup for Llama 3 8B..."

# 1. Install System Dependencies
echo ">>> Installing dependencies..."
apt-get update && apt-get install -y git-lfs python3-pip

# 2. Clone TensorRT-LLM
echo ">>> Cloning TensorRT-LLM..."
if [ ! -d "TensorRT-LLM" ]; then
    git clone https://github.com/NVIDIA/TensorRT-LLM.git
fi
cd TensorRT-LLM

# 3. Install Python Package
echo ">>> Installing tensorrt_llm package..."
# Using the pre-built wheel is much faster than building from source
pip3 install tensorrt_llm -U --pre --extra-index-url https://pypi.nvidia.com
pip3 install -r examples/llama/requirements.txt

# 4. Download Llama 3 Model
echo ">>> Downloading Llama 3 8B Instruct..."
export HF_TOKEN=$HF_TOKEN
MODEL_DIR="./Meta-Llama-3-8B-Instruct"

if [ ! -d "$MODEL_DIR" ]; then
    git lfs install
    git clone https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct $MODEL_DIR
    # Note: If git clone fails due to auth, ensure the user provided a valid read-access token
else
    echo "Model directory exists, skipping download."
fi

# 5. Quantize (FP8)
echo ">>> Quantizing model to FP8..."
OUTPUT_CHECKPOINT="./tllm_checkpoint_1gpu_fp8"
if [ ! -d "$OUTPUT_CHECKPOINT" ]; then
    python3 examples/llama/convert_checkpoint.py \
        --model_dir $MODEL_DIR \
        --output_dir $OUTPUT_CHECKPOINT \
        --dtype float16 \
        --qformat fp8 \
        --kv_cache_dtype fp8 \
        --tp_size 1 \
        --calibrate_size 512
else
    echo "Checkpoint exists, skipping quantization."
fi

# 6. Build Engine
echo ">>> Building TensorRT Engine..."
ENGINE_DIR="./tmp/llama/8B/trt_engines/fp8/1-gpu"
if [ ! -d "$ENGINE_DIR" ]; then
    trtllm-build --checkpoint_dir $OUTPUT_CHECKPOINT \
        --output_dir $ENGINE_DIR \
        --gpt_attention_plugin float16 \
        --gemm_plugin float16 \
        --max_input_len 1024 \
        --max_output_len 256 \
        --max_batch_size 1
else
    echo "Engine exists, skipping build."
fi

echo ">>> Setup Complete!"
echo "To serve the model, run:"
echo "trtllm-serve --model_path $ENGINE_DIR --tokenizer_path $MODEL_DIR --port 8000"
