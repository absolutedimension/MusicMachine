# MusicGen Text-to-Audio Generator

A Streamlit web application for generating music from text descriptions using Facebook's MusicGen model.

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

The `--server.address 0.0.0.0` flag allows the app to be accessed remotely from your local machine.

### 3. Access the Application

Once running, you can access the app via:
- **Local**: `http://localhost:8501`
- **Remote**: `http://20.171.31.27:8501` (your VM's public IP)

### 4. Azure VM Network Configuration

Make sure port 8501 is open in your Azure VM's Network Security Group:

1. Go to Azure Portal → Your VM → Networking
2. Add an inbound port rule:
   - **Port**: 8501
   - **Protocol**: TCP
   - **Action**: Allow
   - **Source**: Any (or your IP for security)

## Features

- 🎵 Text-to-audio generation using MusicGen-small model
- ⏱️ Adjustable audio duration (5-30 seconds)
- 🎚️ Guidance scale control for prompt adherence
- 📥 Download generated audio as WAV files
- 🎹 Example prompts for quick testing
- 💻 Works on CPU (no GPU required, though GPU will be faster)

## Usage Tips

- Be descriptive in your prompts (e.g., "lo-fi hip hop beat with smooth bass")
- First generation may take longer as the model downloads
- The model will be cached after first use for faster subsequent generations
- On a Standard B2as v2 VM (2 vCPUs, 8GB RAM), generation typically takes 1-3 minutes

## Troubleshooting

- **Out of memory errors**: Try reducing the duration or restart the VM
- **Slow generation**: This is normal on CPU. Consider using a GPU-enabled VM for faster results
- **Connection refused**: Check that port 8501 is open in Azure NSG and the app is running with `--server.address 0.0.0.0`


