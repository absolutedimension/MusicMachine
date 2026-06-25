# ✅ Deployment Status

## Files Successfully Deployed to VM

All files have been copied to your Azure VM at:
- **Location**: `/home/dk-audio-machine/audio-pipeline/`
- **Backend**: `/home/dk-audio-machine/audio-pipeline/backend/`

### Deployed Files:
- ✅ `backend/vast_manager.py` - Vast.ai API client
- ✅ `backend/orchestrator_server.py` - REST API server
- ✅ `backend/audio_generator.py` - GPU worker script
- ✅ `backend/requirements.txt` - Python dependencies
- ✅ `backend/Dockerfile` - Docker image for GPU instances
- ✅ `setup_vm.sh` - Automated setup script
- ✅ `complete_setup_manual.sh` - Manual setup script (with sudo prompts)
- ✅ `audio_orchestrator.service` - Systemd service file

## Next Steps - Complete Setup on VM

SSH into your VM and complete the setup:

```bash
ssh -i dk-audio-machine_key.pem dk-audio-machine@20.171.31.27
```

### Step 1: Run Manual Setup (requires sudo password)

```bash
cd /home/dk-audio-machine/audio-pipeline
chmod +x complete_setup_manual.sh
./complete_setup_manual.sh
```

This will:
- Install system packages (python3-pip, python3-venv, nginx, git)
- Create Python virtual environment
- Install all Python dependencies
- Setup systemd service
- Configure Nginx

**You'll be prompted for your sudo password during this step.**

### Step 2: Configure Vast.ai

```bash
cd /home/dk-audio-machine/audio-pipeline/backend

# Add your Vast.ai API key
nano vastai.config
# Add this line: VASTAI_API_KEY=your_actual_api_key_here
# Save and exit (Ctrl+X, Y, Enter)

# Generate SSH key for Vast.ai instances
ssh-keygen -t rsa -b 4096 -f vast_generated_key -N ''
```

### Step 3: Start the Service

```bash
# Start the orchestrator
sudo systemctl start audio_orchestrator

# Check status
sudo systemctl status audio_orchestrator

# View logs
sudo journalctl -u audio_orchestrator -f
```

### Step 4: Test the API

From your local machine or VM:

```bash
# Health check
curl -X POST http://20.171.31.27:8080/api/status

# Should return: {"status": "running", "role": "audio_orchestrator", ...}
```

## Alternative: If Sudo Access is Limited

If you can't use sudo, you can run the orchestrator manually:

```bash
cd /home/dk-audio-machine/audio-pipeline/backend

# Install dependencies in user space (if python3-pip is available)
pip3 install --user -r requirements.txt

# Run manually
python3 orchestrator_server.py
```

Or use a process manager like `screen` or `tmux`:

```bash
screen -S audio_orchestrator
cd /home/dk-audio-machine/audio-pipeline/backend
source venv/bin/activate  # After venv is created
python3 orchestrator_server.py
# Press Ctrl+A then D to detach
```

## API Endpoints

Once running, the orchestrator provides these endpoints:

- `POST /api/status` - Health check
- `POST /api/search-gpu` - Search for GPU instances
- `POST /api/rent-gpu` - Rent a GPU instance
- `POST /api/generate-audio` - Generate audio on GPU
- `POST /api/instance-status` - Check instance status
- `POST /api/stop-instance` - Stop instance to save costs
- `POST /api/list-instances` - List all instances

## Troubleshooting

### Port 8080 not accessible
- Check Azure NSG: Portal → VM → Networking → Add inbound rule for port 8080

### Service won't start
```bash
sudo journalctl -u audio_orchestrator -n 50
```

### Check if files are in place
```bash
ls -la /home/dk-audio-machine/audio-pipeline/backend/
```

### Test Vast.ai connection
```bash
cd /home/dk-audio-machine/audio-pipeline/backend
source venv/bin/activate
python3 -c "from vast_manager import VastAIManager; m = VastAIManager(); print(m.list_instances())"
```

## Summary

✅ **Files deployed successfully**
⏳ **Next**: Complete setup on VM (requires sudo password)
⏳ **Then**: Configure Vast.ai API key
⏳ **Finally**: Start the service

The audio pipeline is ready to orchestrate GPU instances for music generation!


