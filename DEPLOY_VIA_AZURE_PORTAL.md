# Deploy via Azure Portal (Easiest Method)

Since SSH authentication is having issues, here's how to deploy using Azure Portal:

## Step 1: Access VM via Azure Portal

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to: **Virtual machines** → **dk-audio-machine**
3. Click **Connect** → **Bastion** (or **Serial Console**)

## Step 2: Upload Files

### Method A: Using Azure Portal File Upload

1. In Bastion, you'll have a file transfer option
2. Upload the `audio-pipeline-deploy.tar.gz` file
3. Or upload individual files from the `backend/` directory

### Method B: Using wget/curl in Bastion

1. First, upload `audio-pipeline-deploy.tar.gz` to a cloud storage (OneDrive, Google Drive, etc.)
2. Get a direct download link
3. In Bastion terminal, run:
   ```bash
   cd /home/azureuser
   wget <your_download_link> -O audio-pipeline-deploy.tar.gz
   tar -xzf audio-pipeline-deploy.tar.gz -C audio-pipeline/
   ```

## Step 3: Setup on VM

Once files are on the VM, run:

```bash
cd /home/azureuser/audio-pipeline
chmod +x setup_vm.sh
sudo ./setup_vm.sh
```

## Step 4: Configure

```bash
cd /home/azureuser/audio-pipeline/backend

# Add Vast.ai API key
nano vastai.config
# Add: VASTAI_API_KEY=your_key_here

# Generate SSH key for Vast.ai
ssh-keygen -t rsa -b 4096 -f vast_generated_key -N ''
```

## Step 5: Start Service

```bash
sudo systemctl start audio_orchestrator
sudo systemctl status audio_orchestrator
```

## Alternative: Copy-Paste Files

If file upload is difficult, you can create files directly in Bastion:

1. Create directory:
   ```bash
   mkdir -p /home/azureuser/audio-pipeline/backend
   cd /home/azureuser/audio-pipeline/backend
   ```

2. Create each file using `nano`:
   ```bash
   nano vast_manager.py
   # Paste content from your local file
   # Save with Ctrl+X, then Y, then Enter
   ```

3. Repeat for:
   - `orchestrator_server.py`
   - `audio_generator.py`
   - `requirements.txt`

4. Then run setup:
   ```bash
   cd /home/azureuser/audio-pipeline
   chmod +x setup_vm.sh
   sudo ./setup_vm.sh
   ```


