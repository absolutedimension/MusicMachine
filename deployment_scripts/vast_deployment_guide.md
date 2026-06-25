# Vast.ai Deployment Guide for Blender Avatar Streamer

This guide will help you manually set up a GPU instance on Vast.ai to host your Blender Avatar Streamer.

## Prerequisites

1.  **Docker Hub Account**: You need a registry to host your Docker image. Create one at [hub.docker.com](https://hub.docker.com/) if you haven't.
2.  **Docker Installed**: Ensure Docker Desktop is running on your machine.
3.  **Vast.ai Account**: You already have this with credits added.

---

## Step 1: Build and Push Docker Image

Vast.ai cannot read files from your computer; it downloads them from a Docker Registry.

1.  **Open Terminal** and go to your backend directory:
    ```bash
    cd /Users/deepakkumarrai/Documents/AnimationLypSyncReserch/BlenderAvatarStreamer/backend
    ```

2.  **Log in to Docker**:
    ```bash
    docker login
    ```
    *(Enter your Docker Hub username and password)*

3.  **Build the Image**:
    *Replace `yourusername` with your actual Docker Hub username.*
    ```bash
    docker build -t yourusername/blender-avatar-streamer:latest .
    ```

4.  **Push the Image**:
    ```bash
    docker push yourusername/blender-avatar-streamer:latest
    ```
    *Wait for the upload to finish. This might take a while depending on your internet speed.*

---

## Step 2: Create a Template on Vast.ai

1.  Log in to [Vast.ai Console](https://cloud.vast.ai/templates/).
2.  Click on **Templates** in the left sidebar.
3.  Click **Create New Instance**.
4.  **Image Path**: Enter the name of the image you just pushed:
    *   `yourusername/blender-avatar-streamer:latest`
5.  **Docker Options**:
    *   We need access to the GPU and Host Networking for WebRTC to work smoothly.
    *   Paste this exactly:
        ```text
        --gpus all --network host --restart unless-stopped
        ```
6.  **Launch Mode**:
    *   Select **Run a generic Docker image**.
    *   (Optional) If you want to debug, you can select SSH, but the `Dockerfile` already has a CMD entry to run the server.
7.  **On Start Script**:
    *   Leave this **Empty** (Our Dockerfile handles the startup command).
8.  **Disk SpaceTo Allocate**:
    *   Set this to at least **10GB** to be safe (The image includes Blender and CUDA libraries).
9.  Click **Select & Save** (or "Create Template").

---

## Step 3: Rent a GPU Instance

1.  Click **Search** (or "Create Workergroup" if using serverless, but standard "Search" is best for persistent servers).
2.  **Filters**:
    *   **GPU RAM**: 8GB+ is plenty for this avatar (RTX 3070, 3080, 3090, or 4090).
    *   **Reliability**: > 95%.
    *   **Max Instance Cost**: Set your budget (e.g., $0.50/hr).
    *   **Upload/Download Speed**: **Crucial**. Look for > 100 Mbps (Up/Down) since this is a video streaming app.
3.  **Pick a Machine**:
    *   Click **Rent** on a machine that fits your criteria.
    *   Confirm the Template is the one you created in Step 2.

---

## Step 4: Connect & Test

1.  Go to the **Instances** tab.
2.  Wait for the status to turn **Running**.
3.  **Get the IP Address**:
    *   Since we used `--network host`, the server is running on the machine's public IP on port `8080`.
    *   Look for the **Public IP** of the machine (Click the "IP" or "Connect" button to check details).
4.  **Update Frontend**:
    *   Go to your local `frontend/index.html` (or React app).
    *   Change the server URL from `localhost:8080` to `http://<INSTANCE_PUBLIC_IP>:8080`.
5.  **Test**:
    *   Open your frontend.
    *   The WebRTC connection should establish with the remote Blender instance.

---

## Troubleshooting

*   **Process Exited**: View the logs by clicking the "Logs" icon on the instance card in Vast.ai.
*   **Connection Failed**:
    *   Check if the instance has a Public IP (some are forwarded ports only).
    *   **Host Networking warning**: On Vast setup, ensure the machine supports generic open internet traffic. Most do.
    *   If `--network host` fails, remove it from Docker Options and instead Map Port `8080:8080` and `UDP 50000-50100` in the "Port Mapping" section of the Template setup.
