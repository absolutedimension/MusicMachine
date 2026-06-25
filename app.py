import streamlit as st
import torch
from transformers import AutoProcessor, MusicgenForConditionalGeneration
import scipy.io.wavfile as wavfile
import numpy as np
import io
import os
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="MusicGen Audio Generator",
    page_icon="🎵",
    layout="wide"
)

# Title and description
st.title("🎵 MusicGen Text-to-Audio Generator")
st.markdown("Generate music from text descriptions using Facebook's MusicGen model")

# Initialize session state for model loading
@st.cache_resource
def load_model():
    """Load the MusicGen model and processor (cached to avoid reloading)"""
    try:
        st.info("Loading MusicGen model... This may take a few minutes on first run.")
        processor = AutoProcessor.from_pretrained("facebook/musicgen-small")
        model = MusicgenForConditionalGeneration.from_pretrained("facebook/musicgen-small")
        
        # Use CPU if CUDA is not available
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model.to(device)
        
        st.success(f"Model loaded successfully on {device}!")
        return processor, model, device
    except Exception as e:
        st.error(f"Error loading model: {str(e)}")
        return None, None, None

# Sidebar for settings
with st.sidebar:
    st.header("⚙️ Settings")
    
    # Audio duration slider
    duration = st.slider(
        "Audio Duration (seconds)",
        min_value=5,
        max_value=30,
        value=10,
        step=1,
        help="Length of the generated audio in seconds"
    )
    
    # Guidance scale (optional, for better quality)
    guidance_scale = st.slider(
        "Guidance Scale",
        min_value=1.0,
        max_value=10.0,
        value=3.0,
        step=0.5,
        help="Higher values make the model follow the prompt more closely"
    )
    
    st.markdown("---")
    st.markdown("### 💡 Tips")
    st.markdown("""
    - Be descriptive in your prompts
    - Examples: "lo-fi hip hop beat", "jazz piano solo", "electronic dance music"
    - First generation may take longer
    """)

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    # Text input for prompt
    prompt = st.text_area(
        "Enter your music prompt:",
        placeholder="e.g., lo-fi hip hop beat with smooth bass",
        height=100,
        help="Describe the type of music you want to generate"
    )
    
    # Generate button
    generate_button = st.button("🎹 Generate Audio", type="primary", use_container_width=True)

with col2:
    st.markdown("### 📝 Example Prompts")
    example_prompts = [
        "lo-fi hip hop beat",
        "jazz piano solo",
        "electronic dance music",
        "acoustic guitar melody",
        "classical orchestral piece",
        "rock drum beat"
    ]
    
    for example in example_prompts:
        if st.button(f"📌 {example}", key=example, use_container_width=True):
            st.session_state.example_prompt = example

# Load example prompt if selected
if 'example_prompt' in st.session_state:
    prompt = st.session_state.example_prompt
    st.text_area("Enter your music prompt:", value=prompt, height=100, key="prompt_input")
    del st.session_state.example_prompt

# Load model
processor, model, device = load_model()

# Generate audio when button is clicked
if generate_button and model is not None:
    if not prompt or prompt.strip() == "":
        st.warning("⚠️ Please enter a prompt before generating audio.")
    else:
        with st.spinner(f"🎵 Generating {duration} seconds of audio... This may take a minute or two."):
            try:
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
                
                # Display success message
                st.success("✅ Audio generated successfully!")
                
                # Display audio player
                st.audio(audio_array, sample_rate=sample_rate)
                
                # Prepare download
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"generated_audio_{timestamp}.wav"
                
                # Convert to WAV format for download
                buffer = io.BytesIO()
                wavfile.write(buffer, sample_rate, (audio_array * 32767).astype(np.int16))
                buffer.seek(0)
                
                # Download button
                st.download_button(
                    label="📥 Download Audio (.wav)",
                    data=buffer.getvalue(),
                    file_name=filename,
                    mime="audio/wav",
                    use_container_width=True
                )
                
                # Display info
                st.info(f"📊 Sample Rate: {sample_rate} Hz | Duration: {duration}s | Device: {device}")
                
            except Exception as e:
                st.error(f"❌ Error generating audio: {str(e)}")
                st.exception(e)

elif generate_button and model is None:
    st.error("❌ Model failed to load. Please check the error messages above.")

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray;'>"
    "Powered by Facebook's MusicGen | Built with Streamlit"
    "</div>",
    unsafe_allow_html=True
)


