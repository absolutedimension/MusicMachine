# Audio Generation Pipeline with Vast.ai GPU Orchestration

This is an audio generation pipeline that uses **Vast.ai** to dynamically rent GPU instances on-demand for generating music using Facebook's MusicGen model. The architecture mirrors the video pipeline pattern from BlenderAvatarStreamer.

## Architecture

```
┌─────────────────┐
│   Azure VM      │  Control Plane (Orchestrator)
│  (20.171.31.27) │  - Web API Server
│                 │  - Vast.ai Manager
│                 │  - File Transfer Coordinator
└────────┬────────┘
         │
         │ SSH/API
         │
         ▼
┌─────────────────┐
│  Vast.ai GPU    │  Render Plane (On-Demand)
│   Instances     │  - MusicGen Model
│  (RTX 4090)     │  - Audio Generation
│                 │  - Auto-shutdown after job
└─────────────────┘
```

## Components

### 1. **Control Plane (Azure VM)**
- `orchestrator_server.py` - REST API server for managing GPU instances and jobs
- `vast_manager.py` - Vast.ai API client for instance lifecycle management
- Handles: instance creation, file transfers, job orchestration

### 2. **Render Plane (Vast.ai GPU)**
- `audio_generator.py` - Worker script that runs on GPU instances
- Uses MusicGen-small model for text-to-audio generation
- Generates WAV files from text prompts

## Setup Instructions

### Step 1: Deploy to Azure VM

From your local machine, run:

```bash
chmod +x deploy_to_vm.sh
./deploy_to_vm.sh
```

This will:
- Copy all files to the VM
- Run setup script to install dependencies
- Configure systemd service

### Step 2: Configure Vast.ai on VM

SSH into your VM:

```bash
ssh azureuser@20.171.31.27
```

Then configure Vast.ai:

```bash
cd /home/azureuser/audio-pipeline/backend

# 1. Set your Vast.ai API key
echo 'VASTAI_API_KEY=your_vast_ai_api_key_here' > vastai.config

# 2. Generate SSH key for Vast.ai instances
ssh-keygen -t rsa -b 4096 -f vast_generated_key -N ''
```

### Step 3: Start the Orchestrator

```bash
sudo systemctl start audio_orchestrator
sudo systemctl status audio_orchestrator
```

Check logs:
```bash
sudo journalctl -u audio_orchestrator -f
```

## API Endpoints

The orchestrator server runs on port 8080. All endpoints use POST:

### Search for GPU Instances
```bash
curl -X POST http://20.171.31.27:8080/api/search-gpu \
  -H "Content-Type: application/json" \
  -d '{"gpu_name": "RTX 4090", "limit": 5}'
```

### Rent a GPU Instance
```bash
curl -X POST http://20.171.31.27:8080/api/rent-gpu \
  -H "Content-Type: application/json" \
  -d '{"offer_id": "12345"}'
```

### Generate Audio
```bash
curl -X POST http://20.171.31.27:8080/api/generate-audio \
  -H "Content-Type: application/json" \
  -d '{
    "instance_id": 12345,
    "prompt": "lo-fi hip hop beat",
    "duration": 10,
    "guidance_scale": 3.0
  }'
```

### Check Instance Status
```bash
curl -X POST http://20.171.31.27:8080/api/instance-status \
  -H "Content-Type: application/json" \
  -d '{"instance_id": 12345}'
```

### Stop Instance (Save Costs)
```bash
curl -X POST http://20.171.31.27:8080/api/stop-instance \
  -H "Content-Type: application/json" \
  -d '{"instance_id": 12345}'
```

## Workflow Example

1. **Search for GPU**: Find available RTX 4090 instances
2. **Rent Instance**: Create a new GPU instance on Vast.ai
3. **Generate Audio**: Submit a job with text prompt
4. **Monitor**: Check status and logs
5. **Download**: Retrieve generated audio file
6. **Stop Instance**: Shut down to save costs

## Cost Management

- Instances are **stopped automatically** when not in use
- Start instances only when needed for generation
- Typical cost: $0.30-0.60/hour for RTX 4090
- Generation time: 1-3 minutes per 10-second audio clip

## Troubleshooting

### Service won't start
```bash
sudo journalctl -u audio_orchestrator -n 50
```

### Check if port 8080 is open
```bash
sudo netstat -tlnp | grep 8080
```

### Test Vast.ai connection
```bash
cd /home/azureuser/audio-pipeline/backend
source venv/bin/activate
python3 -c "from vast_manager import VastAIManager; m = VastAIManager(); print(m.list_instances())"
```

### File transfer issues
- Ensure SSH key is properly configured
- Check that instance is in 'running' status
- Verify SSH connectivity with `vast_manager.py` debug logs

## Integration with Streamlit App

You can integrate this with the Streamlit app (`app.py`) by:

1. Modifying `app.py` to call the orchestrator API instead of running locally
2. The Streamlit app becomes a frontend that submits jobs to the orchestrator
3. Jobs run on GPU instances, results are returned to the Streamlit app

## Next Steps

- [ ] Add WebSocket support for real-time job status updates
- [ ] Implement proper file download via SCP
- [ ] Add job queue system for multiple concurrent requests
- [ ] Create web UI for managing instances and jobs
- [ ] Add cost tracking and budgeting


