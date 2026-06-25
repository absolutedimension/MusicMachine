import asyncio
import json
import logging
import os
from aiohttp import web
import aiohttp_cors

# Import Manager
from vast_manager import VastAIManager
manager = VastAIManager()

# Get absolute path to this script's directory
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))

# Configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("audio_orchestrator")

async def search_gpu(request):
    """Search for available GPU instances on Vast.ai"""
    try:
        data = await request.json()
        gpu_name = data.get('gpu_name', 'RTX 4090')
        limit = data.get('limit', 5)
        
        offers = manager.search_offers(gpu_name=gpu_name, limit=limit)
        return web.json_response({"success": True, "offers": offers})
    except Exception as e:
        logger.error(f"Search failed: {e}")
        return web.json_response({"success": False, "error": str(e)}, status=500)

async def rent_gpu(request):
    """Rent a GPU instance from Vast.ai"""
    try:
        data = await request.json()
        offer_id = data.get('offer_id')
        if not offer_id:
             return web.json_response({"success": False, "error": "Missing offer_id"}, status=400)
        
        new_id = manager.create_instance(offer_id)
        if new_id:
            return web.json_response({"success": True, "instance_id": new_id})
        return web.json_response({"success": False, "error": "Failed to create instance"}, status=500)
    except Exception as e:
        logger.error(f"Rent failed: {e}")
        return web.json_response({"success": False, "error": str(e)}, status=500)

async def generate_audio(request):
    """Generate audio on a GPU instance"""
    try:
        data = await request.json()
        instance_id = data.get('instance_id')
        prompt = data.get('prompt')
        duration = data.get('duration', 10)
        guidance_scale = data.get('guidance_scale', 3.0)
        
        if not instance_id or not prompt:
            return web.json_response({"success": False, "error": "Missing instance_id or prompt"}, status=400)
        
        # Ensure instance is running
        instances = manager.list_instances()
        target_instance = next((i for i in instances if str(i.get('id')) == str(instance_id)), None)
        
        if not target_instance:
            return web.json_response({"success": False, "error": "Instance not found"}, status=404)
        
        actual_status = target_instance.get('actual_status')
        if actual_status != 'running':
            logger.info(f"Starting instance {instance_id}...")
            if manager.start_instance(instance_id):
                if not manager.wait_for_status(instance_id, 'running'):
                    return web.json_response({"success": False, "error": "Failed to start instance"}, status=500)
                await asyncio.sleep(10)  # Wait for SSH to stabilize
            else:
                return web.json_response({"success": False, "error": "Failed to start instance"}, status=500)
        
        # Define background task
        async def background_generation_task(inst_id, audio_prompt, audio_duration, audio_guidance):
            logger.info(f"Starting background audio generation for {inst_id}...")
            
            # 1. Transfer script
            script_filename = "audio_generator.py"
            local_script_path = os.path.join(BACKEND_DIR, script_filename)
            remote_script_path = f"/root/{script_filename}"
            
            logger.info(f"Transferring script...")
            script_success = await asyncio.to_thread(manager.copy_file, inst_id, local_script_path, remote_script_path)
            if not script_success:
                logger.error("Script transfer failed")
                return
            
            # 2. Prepare job data
            job_data = {
                "prompt": audio_prompt,
                "duration": audio_duration,
                "guidance_scale": audio_guidance,
                "output_path": "/root/output.wav"
            }
            
            # 3. Execute generation
            job_json = json.dumps(job_data)
            cmd = f"echo '{job_json}' | python3 {remote_script_path}"
            logger.info(f"Executing: {cmd}")
            output = await asyncio.to_thread(manager.execute_command, inst_id, cmd)
            
            if output:
                logger.info(f"Generation output: {output}")
                try:
                    result = json.loads(output.strip())
                    if result.get('success'):
                        logger.info(f"Audio generated successfully: {result.get('output_path')}")
                    else:
                        logger.error(f"Generation failed: {result.get('error')}")
                except json.JSONDecodeError:
                    logger.error(f"Failed to parse output: {output}")
            else:
                logger.error("No output from generation command")
        
        # Fire and forget
        asyncio.create_task(background_generation_task(instance_id, prompt, duration, guidance_scale))
        
        return web.json_response({
            "success": True,
            "message": "Audio generation started in background",
            "instance_id": instance_id
        })
        
    except Exception as e:
        logger.error(f"Generation launch failed: {e}")
        return web.json_response({"success": False, "error": str(e)}, status=500)

async def download_audio(request):
    """Download generated audio from GPU instance"""
    try:
        data = await request.json()
        instance_id = data.get('instance_id')
        remote_path = data.get('remote_path', '/root/output.wav')
        local_path = data.get('local_path', os.path.join(BACKEND_DIR, 'generated_audio.wav'))
        
        if not instance_id:
            return web.json_response({"success": False, "error": "Missing instance_id"}, status=400)
        
        # Download file from remote instance
        # Note: This is a simplified version - in production, you'd want to use SCP or similar
        # For now, we'll use the execute_command to read the file and save it locally
        cmd = f"cat {remote_path}"
        output = await asyncio.to_thread(manager.execute_command, instance_id, cmd)
        
        if output:
            # Save to local file
            with open(local_path, 'wb') as f:
                # The output might be text, so we need to handle binary properly
                # For now, this is a placeholder - actual implementation would use SCP
                pass
            
            return web.json_response({
                "success": True,
                "local_path": local_path,
                "message": "Audio downloaded (placeholder - implement proper SCP)"
            })
        else:
            return web.json_response({"success": False, "error": "Failed to download audio"}, status=500)
            
    except Exception as e:
        logger.error(f"Download failed: {e}")
        return web.json_response({"success": False, "error": str(e)}, status=500)

async def get_instance_status(request):
    """Get status of a GPU instance"""
    try:
        data = await request.json()
        instance_id = data.get("instance_id")
        if not instance_id:
            return web.json_response({"success": False, "error": "Missing instance_id"}, status=400)

        # Check instance status via API
        instances = manager.list_instances()
        target = next((i for i in instances if str(i.get('id')) == str(instance_id)), None)
        
        if not target:
            return web.json_response({"success": False, "error": "Instance not found"}, status=404)
        
        status_info = {
            "instance_id": instance_id,
            "status": target.get('actual_status'),
            "ssh_host": target.get('ssh_host'),
            "ssh_port": target.get('ssh_port')
        }
        
        # If running, get GPU info
        if target.get('actual_status') == 'running':
            cmd = "nvidia-smi --query-gpu=name,utilization.gpu,memory.used,memory.total --format=csv,noheader"
            gpu_info = await asyncio.to_thread(manager.execute_command, instance_id, cmd)
            if gpu_info:
                status_info["gpu_info"] = gpu_info.strip()
        
        return web.json_response({"success": True, "status": status_info})
        
    except Exception as e:
        logger.error(f"Status check failed: {e}")
        return web.json_response({"success": False, "error": str(e)}, status=500)

async def stop_instance(request):
    """Stop a GPU instance to save costs"""
    try:
        data = await request.json()
        instance_id = data.get("instance_id")
        if not instance_id:
            return web.json_response({"success": False, "error": "Missing instance_id"}, status=400)
        
        success = manager.stop_instance(instance_id)
        if success:
            return web.json_response({"success": True, "message": f"Instance {instance_id} stopped"})
        else:
            return web.json_response({"success": False, "error": "Failed to stop instance"}, status=500)
            
    except Exception as e:
        logger.error(f"Stop failed: {e}")
        return web.json_response({"success": False, "error": str(e)}, status=500)

async def list_instances(request):
    """List all Vast.ai instances"""
    try:
        instances = manager.list_instances()
        return web.json_response({"success": True, "instances": instances})
    except Exception as e:
        logger.error(f"List failed: {e}")
        return web.json_response({"success": False, "error": str(e)}, status=500)

async def get_status(request):
    """Health check endpoint"""
    return web.json_response({
        "status": "running",
        "role": "audio_orchestrator",
        "region": "azure-westus3"
    })

async def main():
    app = web.Application(client_max_size=1024**3 * 10)  # 10GB limit
    
    # Routes
    app.router.add_post("/api/status", get_status)
    app.router.add_post("/api/search-gpu", search_gpu)
    app.router.add_post("/api/rent-gpu", rent_gpu)
    app.router.add_post("/api/generate-audio", generate_audio)
    app.router.add_post("/api/download-audio", download_audio)
    app.router.add_post("/api/instance-status", get_instance_status)
    app.router.add_post("/api/stop-instance", stop_instance)
    app.router.add_post("/api/list-instances", list_instances)
    
    # CORS
    cors = aiohttp_cors.setup(app, defaults={
        "*": aiohttp_cors.ResourceOptions(
            allow_credentials=True,
            expose_headers="*",
            allow_headers="*",
            allow_methods=["*"],
        )
    })
    for route in list(app.router.routes()):
        cors.add(route)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", 8080)
    logger.info("Audio Orchestrator Server started at http://0.0.0.0:8080")
    await site.start()
    
    # Keep alive
    while True:
        await asyncio.sleep(3600)

if __name__ == "__main__":
    asyncio.run(main())


