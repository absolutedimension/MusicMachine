# 🚀 Start Audio Pipeline - Quick Guide

## Current Status
✅ All files deployed to VM  
⏳ System packages need to be installed (requires sudo password)

## Option 1: Complete Setup (Recommended)

SSH into your VM and run:

```bash
ssh -i dk-audio-machine_key.pem dk-audio-machine@20.171.31.27
cd /home/dk-audio-machine/audio-pipeline
./start_orchestrator.sh
```

**You'll be prompted for your sudo password** to install:
- python3-pip
- python3-venv
- nginx (optional)
- git

## Option 2: Manual Step-by-Step

If the script doesn't work, run these commands manually:

```bash
# 1. Install system packages
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv

# 2. Create virtual environment
cd /home/dk-audio-machine/audio-pipeline/backend
python3 -m venv venv
source venv/bin/activate

# 3. Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Configure Vast.ai (if not done)
echo 'VASTAI_API_KEY=your_actual_key_here' > vastai.config
ssh-keygen -t rsa -b 4096 -f vast_generated_key -N ''

# 5. Start orchestrator
source venv/bin/activate
nohup python3 orchestrator_server.py > orchestrator.log 2>&1 &
echo $! > orchestrator.pid

# 6. Check status
sleep 2
curl -X POST http://localhost:8080/api/status
```

## Option 3: Run Without Virtual Environment (Quick Test)

If you just want to test quickly:

```bash
cd /home/dk-audio-machine/audio-pipeline/backend

# Install minimal deps in user space (if pip3 available)
pip3 install --user aiohttp aiohttp-cors requests

# Run directly
python3 orchestrator_server.py
```

## Check if Running

```bash
# Check process
ps aux | grep orchestrator_server

# Check logs
tail -f /home/dk-audio-machine/audio-pipeline/backend/orchestrator.log

# Test API
curl -X POST http://localhost:8080/api/status
```

## Start as Systemd Service (After Setup)

Once everything is installed:

```bash
sudo cp /home/dk-audio-machine/audio-pipeline/audio_orchestrator.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable audio_orchestrator
sudo systemctl start audio_orchestrator
sudo systemctl status audio_orchestrator
```

## Troubleshooting

### "pip3: command not found"
```bash
sudo apt-get install -y python3-pip
```

### "No module named 'aiohttp'"
```bash
pip3 install --user aiohttp aiohttp-cors requests
# OR
source venv/bin/activate && pip install -r requirements.txt
```

### Port 8080 already in use
```bash
lsof -i :8080
kill <PID>
```

### Check what's running
```bash
cd /home/dk-audio-machine/audio-pipeline/backend
cat orchestrator.pid
ps -p $(cat orchestrator.pid)
```


