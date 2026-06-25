# Deployment Instructions for Azure VM

Since SSH requires authentication, here are multiple ways to deploy:

## Method 1: Manual File Transfer (Recommended)

### Option A: Using Azure Portal (Bastion/Serial Console)

1. **Go to Azure Portal** → Your VM → Connect → Bastion (or Serial Console)
2. **Create directories**:
   ```bash
   mkdir -p /home/azureuser/audio-pipeline/backend
   cd /home/azureuser/audio-pipeline
   ```

3. **Upload files via Azure Portal**:
   - Go to VM → Disks → Upload files
   - Or use Azure Storage Account to transfer files

### Option B: Using SCP with Password

From your local machine:
```bash
# You'll be prompted for password
scp -r backend/* azureuser@20.171.31.27:/home/azureuser/audio-pipeline/backend/
scp setup_vm.sh azureuser@20.171.31.27:/home/azureuser/audio-pipeline/
scp audio_orchestrator.service azureuser@20.171.31.27:/home/azureuser/audio-pipeline/
```

### Option C: Using Deployment Archive

1. **Transfer the archive**:
   ```bash
   scp audio-pipeline-deploy.tar.gz azureuser@20.171.31.27:/home/azureuser/
   ```

2. **On the VM, extract and setup**:
   ```bash
   ssh azureuser@20.171.31.27
   cd /home/azureuser
   tar -xzf audio-pipeline-deploy.tar.gz -C audio-pipeline/
   cd audio-pipeline
   chmod +x setup_vm.sh
   sudo ./setup_vm.sh
   ```

## Method 2: Setup SSH Keys First

If you want passwordless SSH:

1. **Generate SSH key** (if you don't have one):
   ```bash
   ssh-keygen -t rsa -b 4096 -f ~/.ssh/azure_vm_key
   ```

2. **Copy public key to VM**:
   ```bash
   ssh-copy-id -i ~/.ssh/azure_vm_key.pub azureuser@20.171.31.27
   ```

3. **Then run deployment**:
   ```bash
   SSH_CMD="ssh -i ~/.ssh/azure_vm_key" ./deploy_to_vm.sh
   ```

## Method 3: Direct Manual Setup

If you're already SSH'd into the VM:

### Step 1: Install Dependencies
```bash
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv nginx git
```

### Step 2: Create Directory Structure
```bash
mkdir -p /home/azureuser/audio-pipeline/backend
cd /home/azureuser/audio-pipeline/backend
```

### Step 3: Create Files Manually

You can copy-paste the file contents from your local machine, or use `nano`/`vi` to create them.

**Create `vast_manager.py`**, **`orchestrator_server.py`**, **`audio_generator.py`**, and **`requirements.txt`** with the contents from your local files.

### Step 4: Setup Python Environment
```bash
cd /home/azureuser/audio-pipeline/backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 5: Configure Vast.ai
```bash
# Create config file
echo 'VASTAI_API_KEY=your_vast_ai_api_key_here' > vastai.config

# Generate SSH key
ssh-keygen -t rsa -b 4096 -f vast_generated_key -N ''
```

### Step 6: Setup Systemd Service
```bash
# Copy service file
sudo cp /home/azureuser/audio-pipeline/audio_orchestrator.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable audio_orchestrator
```

### Step 7: Start Service
```bash
sudo systemctl start audio_orchestrator
sudo systemctl status audio_orchestrator
```

## Quick Test

Once deployed, test the API:
```bash
curl -X POST http://localhost:8080/api/status
```

Or from your local machine:
```bash
curl -X POST http://20.171.31.27:8080/api/status
```

## Troubleshooting

### If port 8080 is blocked
Check Azure NSG (Network Security Group) rules:
- Azure Portal → VM → Networking → Add inbound port rule
- Port: 8080, Protocol: TCP, Action: Allow

### If service won't start
```bash
sudo journalctl -u audio_orchestrator -n 50
```

### Check if files are in place
```bash
ls -la /home/azureuser/audio-pipeline/backend/
```


