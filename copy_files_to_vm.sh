#!/bin/bash
# Interactive script to copy files with password prompt

VM_IP="20.171.31.27"
VM_USER="dk-audio-machine"
PEM_FILE="./dk-audio-machine_key.pem"
REMOTE_DIR="/home/${VM_USER}/audio-pipeline"

echo "📦 Copying files to Azure VM using PEM file..."
echo ""

# Create remote directory
ssh -i ${PEM_FILE} -o StrictHostKeyChecking=no ${VM_USER}@${VM_IP} "mkdir -p ${REMOTE_DIR}/backend"

# Copy files
echo "Copying backend files..."
scp -i ${PEM_FILE} -o StrictHostKeyChecking=no -r backend/* ${VM_USER}@${VM_IP}:${REMOTE_DIR}/backend/

echo "Copying setup scripts..."
scp -i ${PEM_FILE} -o StrictHostKeyChecking=no setup_vm.sh ${VM_USER}@${VM_IP}:${REMOTE_DIR}/
scp -i ${PEM_FILE} -o StrictHostKeyChecking=no audio_orchestrator.service ${VM_USER}@${VM_IP}:${REMOTE_DIR}/

echo ""
echo "✅ Files copied!"
echo ""
echo "Next: SSH into VM and run setup:"
echo "  ssh ${VM_USER}@${VM_IP}"
echo "  cd ${REMOTE_DIR}"
echo "  chmod +x setup_vm.sh"
echo "  sudo ./setup_vm.sh"
