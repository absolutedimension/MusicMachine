#!/bin/bash
# Deployment script to set up audio pipeline on Azure VM
# Run this script on your local machine to deploy to the Azure VM

set -e

VM_IP="20.171.31.27"
VM_USER="dk-audio-machine"  # VM username
PEM_FILE="./dk-audio-machine_key.pem"
LOCAL_BACKEND_DIR="./backend"
REMOTE_APP_DIR="/home/${VM_USER}/audio-pipeline"

echo "🚀 Deploying Audio Pipeline to Azure VM (${VM_IP})..."

# Use PEM file for authentication
SSH_CMD="ssh -i ${PEM_FILE} -o StrictHostKeyChecking=no ${VM_USER}@${VM_IP}"
SCP_CMD="scp -i ${PEM_FILE} -o StrictHostKeyChecking=no"

# 1. Create remote directory structure
echo "📁 Creating remote directories..."
$SSH_CMD "mkdir -p ${REMOTE_APP_DIR}/backend"

# 2. Copy backend files
echo "📦 Copying backend files..."
$SCP_CMD -r ${LOCAL_BACKEND_DIR}/* ${VM_USER}@${VM_IP}:${REMOTE_APP_DIR}/backend/

# 3. Copy deployment scripts
echo "📜 Copying deployment scripts..."
$SCP_CMD setup_vm.sh ${VM_USER}@${VM_IP}:${REMOTE_APP_DIR}/
$SCP_CMD audio_orchestrator.service ${VM_USER}@${VM_IP}:${REMOTE_APP_DIR}/

# 4. Run setup script on VM
echo "⚙️  Running setup on VM..."
$SSH_CMD "cd ${REMOTE_APP_DIR} && chmod +x setup_vm.sh && sudo ./setup_vm.sh"

echo "✅ Deployment complete!"
echo ""
echo "Next steps:"
echo "1. SSH into the VM: ssh ${VM_USER}@${VM_IP}"
echo "2. Configure Vast.ai API key:"
echo "   cd ${REMOTE_APP_DIR}/backend"
echo "   echo 'VASTAI_API_KEY=your_key_here' > vastai.config"
echo "3. Generate SSH key for Vast.ai:"
echo "   ssh-keygen -t rsa -b 4096 -f vast_generated_key -N ''"
echo "4. Start the orchestrator service:"
echo "   sudo systemctl start audio_orchestrator"
echo "   sudo systemctl status audio_orchestrator"

