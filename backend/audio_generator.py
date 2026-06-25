"""
Audio Generation Worker Script
Runs on Vast.ai GPU instances to generate audio using MusicGen
"""
import os
import sys
import json
import torch
from transformers import AutoProcessor, MusicgenForConditionalGeneration
import scipy.io.wavfile as wavfile
import numpy as np
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def generate_audio(prompt, duration=10, guidance_scale=3.0, output_path="/root/output.wav"):
    """
    Generate audio from text prompt using MusicGen model.
    
    Args:
        prompt: Text description of the music to generate
        duration: Duration in seconds (5-30)
        guidance_scale: Guidance scale for generation (1.0-10.0)
        output_path: Path to save the generated WAV file
    
    Returns:
        Path to generated audio file
    """
    try:
        logger.info(f"Loading MusicGen model...")
        device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Using device: {device}")
        
        # Load model and processor
        processor = AutoProcessor.from_pretrained("facebook/musicgen-small")
        model = MusicgenForConditionalGeneration.from_pretrained("facebook/musicgen-small")
        model.to(device)
        
        logger.info(f"Generating {duration}s of audio for prompt: '{prompt}'")
        
        # Prepare inputs
        inputs = processor(
            text=[prompt],
            padding=True,
            return_tensors="pt",
        ).to(device)
        
        # Generate audio
        audio_values = model.generate(
            **inputs,
            do_sample=True,
            guidance_scale=guidance_scale,
            max_new_tokens=int(duration * 50)  # Approximate tokens for duration
        )
        
        # Convert to numpy array
        audio_array = audio_values[0, 0].cpu().numpy()
        
        # Normalize audio to prevent clipping
        audio_array = audio_array / np.max(np.abs(audio_array))
        
        # Sample rate for MusicGen is typically 32000 Hz
        sample_rate = model.config.audio_encoder.sampling_rate
        
        # Save as WAV file
        wavfile.write(
            output_path,
            sample_rate,
            (audio_array * 32767).astype(np.int16)
        )
        
        logger.info(f"Audio generated successfully: {output_path}")
        logger.info(f"Sample rate: {sample_rate} Hz, Duration: {duration}s")
        
        return output_path
        
    except Exception as e:
        logger.error(f"Error generating audio: {e}")
        raise

if __name__ == "__main__":
    # Read job parameters from stdin (JSON)
    try:
        job_data = json.loads(sys.stdin.read())
        prompt = job_data.get('prompt')
        duration = job_data.get('duration', 10)
        guidance_scale = job_data.get('guidance_scale', 3.0)
        output_path = job_data.get('output_path', '/root/output.wav')
        
        if not prompt:
            logger.error("Missing 'prompt' in job data")
            sys.exit(1)
        
        # Generate audio
        result_path = generate_audio(prompt, duration, guidance_scale, output_path)
        
        # Output result as JSON
        result = {
            "success": True,
            "output_path": result_path,
            "prompt": prompt,
            "duration": duration
        }
        print(json.dumps(result))
        
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        result = {
            "success": False,
            "error": str(e)
        }
        print(json.dumps(result))
        sys.exit(1)


