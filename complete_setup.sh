#!/bin/bash
# Complete setup script - run this on the VM after files are deployed
# Some commands require sudo - you'll be prompted for password

set -e

echo "🔧 Completing Audio Pipeline Setup on Azure VM..."
echo ""

# Step 1: Install system dependencies (requires sudo)
echo "📦 Installing system packages (requires sudo password)..."
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv nginx git

# Step 2: Create virtual environment
echo "🐍 Creating Python virtual environment..."
cd /home/dk-audio-machine/audio-pipeline/backend
python3 -m venv venv
source venv/bin/activate

# Step 3: Install Python dependencies
echo "📚 Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Step 4: Install systemd service (requires sudo)
echo "⚙️  Installing systemd service (requires sudo password)..."
sudo cp /home/dk-audio-machine/audio-pipeline/audio_orchestrator.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable audio_orchestrator

# Step 5: Configure Nginx (requires sudo)
echo "🌐 Configuring Nginx (requires sudo password)..."
sudo tee /etc/nginx/sites-available/audio-pipeline > /dev/null <<EOF
server {
    listen 80;
    server_name _;
    client_max_body_size 100M;

    location /api/ {
        proxy_pass http://localhost:8080;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host \$host;
        proxy_cache_bypass \$http_upgrade;
    }
}
EOF

sudo ln -sf /etc/nginx/sites-available/audio-pipeline /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl restart nginx

echo ""
echo "✅ Setup complete!"
echo ""
echo "⚠️  IMPORTANT: Before starting the service, configure:"
echo "1. Vast.ai API key:"
echo "   cd /home/dk-audio-machine/audio-pipeline/backend"
echo "   echo 'VASTAI_API_KEY=your_key_here' > vastai.config"
echo ""
echo "2. SSH key for Vast.ai:"
echo "   cd /home/dk-audio-machine/audio-pipeline/backend"
echo "   ssh-keygen -t rsa -b 4096 -f vast_generated_key -N ''"
echo ""
echo "3. Start the service:"
echo "   sudo systemctl start audio_orchestrator"
echo "   sudo systemctl status audio_orchestrator"

