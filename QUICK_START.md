# Quick Start Guide - Deploy Audio Pipeline to Azure VM

## Prerequisites

1. **Vast.ai Account** with API key
2. **SSH access** to your Azure VM (20.171.31.27)
3. **Local machine** with SSH and SCP installed

## Step-by-Step Deployment

### 1. Deploy Files to VM

From your local machine (in the MusicMachine directory):

```bash
# Make scripts executable (already done)
chmod +x deploy_to_vm.sh setup_vm.sh

# Deploy everything to VM
./deploy_to_vm.sh
```

This script will:
- Copy all backend files to `/home/azureuser/audio-pipeline/backend`
- Copy setup scripts
- Run the setup script on the VM to install dependencies

### 2. SSH into VM and Configure

```bash
ssh azureuser@20.171.31.27
```

### 3. Configure Vast.ai API Key

```bash
cd /home/azureuser/audio-pipeline/backend

# Create config file with your Vast.ai API key
echo 'VASTAI_API_KEY=your_actual_api_key_here' > vastai.config

# Verify it was created
cat vastai.config
```

**Get your Vast.ai API key:**
1. Go to https://console.vast.ai/
2. Click on your profile → API Keys
3. Create a new API key or copy existing one

### 4. Generate SSH Key for Vast.ai Instances

```bash
cd /home/azureuser/audio-pipeline/backend

# Generate SSH key (no passphrase)
ssh-keygen -t rsa -b 4096 -f vast_generated_key -N ''

# This creates:
# - vast_generated_key (private key - keep secret)
# - vast_generated_key.pub (public key)
```

### 5. Start the Orchestrator Service

```bash
# Start the service
sudo systemctl start audio_orchestrator

# Check status
sudo systemctl status audio_orchestrator

# View logs
sudo journalctl -u audio_orchestrator -f
```

### 6. Test the API

From your local machine or VM:

```bash
# Health check
curl -X POST http://20.171.31.27:8080/api/status

# Search for GPU instances
curl -X POST http://20.171.31.27:8080/api/search-gpu \
  -H "Content-Type: application/json" \
  -d '{"gpu_name": "RTX 4090", "limit": 3}'
```

## Using the Pipeline

### Example: Generate Audio

1. **Search for GPU**:
```bash
curl -X POST http://20.171.31.27:8080/api/search-gpu \
  -H "Content-Type: application/json" \
  -d '{"gpu_name": "RTX 4090", "limit": 1}' | jq
```

2. **Rent an instance** (use offer_id from search):
```bash
curl -X POST http://20.171.31.27:8080/api/rent-gpu \
  -H "Content-Type: application/json" \
  -d '{"offer_id": "12345"}' | jq
```

3. **Generate audio** (use instance_id from rent):
```bash
curl -X POST http://20.171.31.27:8080/api/generate-audio \
  -H "Content-Type: application/json" \
  -d '{
    "instance_id": 12345,
    "prompt": "lo-fi hip hop beat with smooth bass",
    "duration": 10,
    "guidance_scale": 3.0
  }' | jq
```

4. **Check status**:
```bash
curl -X POST http://20.171.31.27:8080/api/instance-status \
  -H "Content-Type: application/json" \
  -d '{"instance_id": 12345}' | jq
```

5. **Stop instance** (to save costs):
```bash
curl -X POST http://20.171.31.27:8080/api/stop-instance \
  -H "Content-Type: application/json" \
  -d '{"instance_id": 12345}' | jq
```

## Troubleshooting

### Service won't start
```bash
# Check logs
sudo journalctl -u audio_orchestrator -n 50

# Common issues:
# - Missing vastai.config file
# - Invalid API key
# - Port 8080 already in use
```

### Port already in use
```bash
# Find what's using port 8080
sudo lsof -i :8080

# Kill the process or change port in orchestrator_server.py
```

### Can't connect to Vast.ai
```bash
# Test API key
cd /home/azureuser/audio-pipeline/backend
source venv/bin/activate
python3 -c "from vast_manager import VastAIManager; m = VastAIManager(); print(m.list_instances())"
```

### File transfer fails
- Ensure SSH key exists: `ls -la vast_generated_key`
- Check instance is running: Use `/api/instance-status`
- Verify SSH connectivity manually

## Next Steps

1. **Integrate with Streamlit**: Modify `app.py` to use the orchestrator API
2. **Add Web UI**: Create a simple dashboard for managing jobs
3. **Implement job queue**: Handle multiple concurrent requests
4. **Add cost tracking**: Monitor GPU usage and costs

## File Structure on VM

```
/home/azureuser/audio-pipeline/
├── backend/
│   ├── vast_manager.py          # Vast.ai API client
│   ├── orchestrator_server.py   # REST API server
│   ├── audio_generator.py       # GPU worker script
│   ├── requirements.txt         # Python dependencies
│   ├── vastai.config            # Vast.ai API key (create this)
│   ├── vast_generated_key       # SSH key for Vast.ai (generate this)
│   └── venv/                    # Python virtual environment
├── setup_vm.sh                  # Setup script
└── audio_orchestrator.service   # Systemd service file
```

## Security Notes

- **Never commit** `vastai.config` or `vast_generated_key` to git
- Add these to `.gitignore`
- Keep your Vast.ai API key secret
- The SSH key should only be readable by the service user


