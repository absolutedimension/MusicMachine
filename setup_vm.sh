#!/bin/bash
# Setup script to run ON the Azure VM
# This installs all dependencies and configures the system

set -e

echo "🔧 Setting up Audio Pipeline on Azure VM..."

# Update system
echo "📦 Updating system packages..."
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv nginx git

# Create virtual environment
echo "🐍 Creating Python virtual environment..."
cd /home/dk-audio-machine/audio-pipeline/backend
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo "📚 Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Install systemd service
echo "⚙️  Installing systemd service..."
sudo cp ../audio_orchestrator.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable audio_orchestrator

# Configure Nginx (optional, for web UI later)
echo "🌐 Configuring Nginx..."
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

echo "✅ Setup complete!"
echo ""
echo "⚠️  IMPORTANT: Before starting the service, configure:"
echo "1. Vast.ai API key in backend/vastai.config"
echo "2. SSH key for Vast.ai in backend/vast_generated_key"
echo ""
echo "Then start the service with:"
echo "  sudo systemctl start audio_orchestrator"

