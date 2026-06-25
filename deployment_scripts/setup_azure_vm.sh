#!/bin/bash
set -e

# Update and Install Dependencies
echo "Update apt..."
sudo apt-get update
echo "Installing dependencies..."
sudo apt-get install -y nginx python3-pip python3-venv git curl ufw

# Install Node.js (Lateat LTS)
if ! command -v node &> /dev/null; then
    echo "Installing Node.js..."
    curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
    sudo apt-get install -y nodejs
fi

# Setup App Directory
APP_DIR="/home/azureuser/app"
mkdir -p $APP_DIR

# Setup Python Virtual Environment
echo "Setting up Python venv..."
cd $APP_DIR/backend
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# Install Python Requirements
echo "Installing Python requirements..."
$APP_DIR/backend/venv/bin/pip install -r $APP_DIR/backend/requirements.txt
$APP_DIR/backend/venv/bin/pip install gunicorn uvloop httptools python-dotenv aiohttp aiohttp_cors vastai

# Setup Nginx
echo "Configuring Nginx..."
sudo cp $APP_DIR/deployment_scripts/nginx_config /etc/nginx/sites-available/default
sudo systemctl restart nginx

# Setup Systemd Service for Backend
echo "Configuring Systemd..."
sudo cp $APP_DIR/deployment_scripts/avatar_backend.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable avatar_backend
sudo systemctl restart avatar_backend

echo "Setup Complete!"
