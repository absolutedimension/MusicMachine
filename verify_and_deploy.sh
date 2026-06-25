#!/bin/bash
# Verify PEM key and attempt deployment

PEM_FILE="./dk-audio-machine_key.pem"
VM_IP="20.171.31.27"

echo "🔍 Verifying PEM key..."
echo ""

# Check if PEM file exists
if [ ! -f "$PEM_FILE" ]; then
    echo "❌ PEM file not found: $PEM_FILE"
    exit 1
fi

# Check permissions
chmod 400 "$PEM_FILE"
echo "✅ PEM file found and permissions set"

# Try to get VM username from Azure (if Azure CLI is available)
if command -v az &> /dev/null; then
    echo ""
    echo "🔍 Checking Azure VM details..."
    VM_USER=$(az vm show --name dk-audio-machine --resource-group dk-audio-machine_group --query "osProfile.adminUsername" -o tsv 2>/dev/null)
    if [ ! -z "$VM_USER" ]; then
        echo "✅ Found VM username: $VM_USER"
        export VM_USER
    fi
fi

# Try common usernames
for USER in azureuser ubuntu admin deepak; do
    echo ""
    echo "🔐 Testing SSH connection as '$USER'..."
    if ssh -i "$PEM_FILE" -o StrictHostKeyChecking=no -o ConnectTimeout=5 -o BatchMode=yes "${USER}@${VM_IP}" "echo 'Connection successful'" 2>/dev/null; then
        echo "✅ Successfully connected as '$USER'"
        export VM_USER="$USER"
        break
    else
        echo "❌ Failed to connect as '$USER'"
    fi
done

if [ -z "$VM_USER" ]; then
    echo ""
    echo "⚠️  Could not establish SSH connection automatically."
    echo ""
    echo "Please try one of these options:"
    echo ""
    echo "Option 1: Manual deployment via Azure Portal"
    echo "  1. Go to Azure Portal → Your VM → Connect → Bastion"
    echo "  2. Upload files using Azure Portal file upload"
    echo "  3. Follow instructions in DEPLOY_INSTRUCTIONS.md"
    echo ""
    echo "Option 2: Verify key and username"
    echo "  - Check Azure Portal → VM → Connect to see the correct username"
    echo "  - Verify the PEM key is the correct one for this VM"
    echo ""
    echo "Option 3: Use Azure CLI to get VM details"
    echo "  az vm show --name dk-audio-machine --resource-group dk-audio-machine_group"
    exit 1
fi

echo ""
echo "🚀 Starting deployment as '$VM_USER'..."
echo ""

# Run deployment
VM_USER="$VM_USER" ./deploy_to_vm.sh


