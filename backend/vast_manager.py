import os
import time
import subprocess
import json
import logging
import requests

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class VastAIManager:
    """
    A manager class to control Vast.ai instances programmatically for audio generation.
    Manages GPU instance lifecycle: create, start, stop, execute commands, transfer files.
    """
    
    def __init__(self, config_path='vastai.config'):
        self.api_key = self._load_api_key(config_path)
        if not self.api_key:
            raise ValueError("VASTAI_API_KEY not found in config")
        self.base_url = "https://console.vast.ai/api/v0"

    def _load_api_key(self, config_path):
        """Loads the API key from the config file."""
        if not os.path.exists(config_path):
            logger.error(f"Config file not found: {config_path}")
            return None
        
        with open(config_path, 'r') as f:
            for line in f:
                if line.startswith('VASTAI_API_KEY='):
                    return line.strip().split('=', 1)[1]
        return None

    def _get_headers(self):
        return {
            'Authorization': f'Bearer {self.api_key}',
            'Accept': 'application/json'
        }

    def list_instances(self):
        """Lists all instances."""
        try:
            url = f"{self.base_url}/instances/"
            resp = requests.get(url, headers=self._get_headers())
            if resp.status_code == 200:
                return resp.json().get('instances', [])
            else:
                logger.error(f"Failed to list instances: {resp.status_code} {resp.text}")
                return []
        except Exception as e:
            logger.error(f"API Error: {e}")
            return []

    def search_offers(self, gpu_name="RTX 4090", limit=5):
        """Searches for available instances matching criteria."""
        try:
            # Construct query for GPU instances suitable for audio generation
            q = {
                "verified": {"eq": True},
                "external": {"eq": False},
                "rentable": {"eq": True},
                "gpu_name": {"eq": gpu_name},
                "num_gpus": {"eq": 1},
                "dph": {"lt": 1.0}
            }
            import urllib.parse
            q_str = urllib.parse.quote(json.dumps(q))
            url = f"{self.base_url}/bundles/?q={q_str}"
            
            resp = requests.get(url, headers=self._get_headers())
            if resp.status_code == 200:
                offers = resp.json().get('offers', [])
                # Sort by price
                offers.sort(key=lambda x: x.get('dph_total', float('inf')))
                return offers[:limit]
            else:
                logger.error(f"Failed to search: {resp.text}")
                return []
        except Exception as e:
            logger.error(f"Search Error: {e}")
            return []

    def create_instance(self, offer_id, image="pytorch/pytorch"):
        """Rents a new instance from an offer."""
        logger.info(f"Renting instance from offer {offer_id}...")
        try:
            url = f"{self.base_url}/asks/{offer_id}/"
            payload = {
                "client_id": "me",
                "image": image,
                "disk": 40,
                "label": "audio-generator",
                "onstart": "apt-get update && apt-get install -y openssh-client && touch /root/started"
            }
            resp = requests.put(url, headers=self._get_headers(), json=payload)
            if resp.status_code == 200 and resp.json().get('success'):
                new_id = resp.json().get('new_contract')
                logger.info(f"Successfully rented instance: {new_id}")
                return new_id
            else:
                logger.error(f"Failed to rent: {resp.text}")
                return None
        except Exception as e:
            logger.error(f"Rent Error: {e}")
            return None

    def start_instance(self, instance_id):
        """Starts a stopped instance."""
        logger.info(f"Attempting to START instance {instance_id}...")
        try:
            url = f"{self.base_url}/instances/{instance_id}/"
            resp = requests.put(url, headers=self._get_headers(), json={'state': 'running'})
            
            if resp.status_code == 200 and resp.json().get('success'):
                 logger.info(f"Instance {instance_id} start command issued.")
                 return True
            else:
                 logger.error(f"Failed to start instance {instance_id}: {resp.text}")
                 return False
        except Exception as e:
            logger.error(f"API Error: {e}")
            return False

    def stop_instance(self, instance_id):
        """Stops a running instance to save costs."""
        logger.info(f"Stopping instance {instance_id} to save cost...")
        try:
            url = f"{self.base_url}/instances/{instance_id}/"
            resp = requests.put(url, headers=self._get_headers(), json={'state': 'stopped'})
            
            if resp.status_code == 200 and resp.json().get('success'):
                 logger.info(f"Instance {instance_id} stop command issued.")
                 return True
            else:
                 logger.error(f"Failed to stop instance {instance_id}: {resp.text}")
                 return False
        except Exception as e:
            logger.error(f"API Error: {e}")
            return False

    def wait_for_status(self, instance_id, status='running', timeout=300, poll_interval=5):
        """Waits for the instance to reach a specific status."""
        logger.info(f"Waiting for instance {instance_id} to become {status}...")
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            instances = self.list_instances()
            if instances:
                target = next((i for i in instances if str(i.get('id')) == str(instance_id)), None)
                if target:
                    current_status = target.get('actual_status') 
                    logger.debug(f"Current status: {current_status}")
                    
                    if current_status == status:
                        logger.info(f"Instance {instance_id} is now {status}.")
                        return True
            time.sleep(poll_interval)
            
        logger.warning(f"Timeout waiting for instance {instance_id} to become {status}.")
        return False

    def get_ssh_connect_command(self, instance_id):
        """Retrieves the SSH connection string for a running instance."""
        instances = self.list_instances()
        if instances:
             target = next((i for i in instances if str(i.get('id')) == str(instance_id)), None)
             if target and target.get('actual_status') == 'running':
                 return f"/usr/bin/ssh -p {target.get('ssh_port')} root@{target.get('ssh_host')}"
        return None

    def execute_command(self, instance_id, command):
        """Executes a command on the remote instance via SSH."""
        ssh_cmd_str = self.get_ssh_connect_command(instance_id)
        if not ssh_cmd_str:
            logger.error("Instance is not running or SSH info unavailable.")
            return None
        
        base_dir = os.path.dirname(os.path.abspath(__file__))
        key_path = os.path.join(base_dir, "vast_generated_key")
        
        full_command = f"{ssh_cmd_str} -i {key_path} -o StrictHostKeyChecking=no '{command}'"
        logger.info(f"Executing remote command: {full_command}")
        
        try:
            result = subprocess.run(full_command, shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout
            else:
                logger.error(f"Remote execution failed: {result.stderr}")
                return None
        except Exception as e:
            logger.error(f"Execution exception: {e}")
            return None

    def _wait_for_ssh_socket(self, host, port, timeout=60):
        import socket
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                with socket.create_connection((host, int(port)), timeout=2):
                    return True
            except (socket.timeout, ConnectionRefusedError, OSError):
                time.sleep(2)
        return False

    def _wait_for_ssh_login(self, ssh_bin, port, key_path, host, timeout=60):
        cmd = f"{ssh_bin} -p {port} -i {key_path} -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -o ConnectTimeout=5 root@{host} exit"
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                res = subprocess.run(cmd, shell=True, capture_output=True)
                if res.returncode == 0:
                    return True
            except:
                pass
            time.sleep(3)
        return False

    def copy_file(self, instance_id, local_path, remote_path):
        """Copies a file to the remote instance via SSH pipe (no SCP dependency)."""
        ssh_info = None
        for _ in range(10):
            ssh_info = self.get_ssh_connect_command(instance_id)
            if ssh_info:
                break
            logger.info(f"Waiting for SSH info for instance {instance_id}...")
            time.sleep(5)
            
        if not ssh_info:
            logger.error("Instance not ready for file transfer (SSH info missing after retries).")
            return False
            
        ssh_bin = "/usr/bin/ssh"
        base_dir = os.path.dirname(os.path.abspath(__file__))
        key_path = os.path.join(base_dir, "vast_generated_key")
        
        parts = ssh_info.split()
        port = parts[2]
        host = parts[3].split('@')[1]

        logger.info(f"Checking actual SSH connectivity to {host}:{port}...")
        if not self._wait_for_ssh_socket(host, port):
             logger.error("SSH port failed to open after timeout.")
             return False
        
        if not self._wait_for_ssh_login(ssh_bin, port, key_path, host):
             logger.error("SSH login failed after timeout.")
             return False
            
        ssh_base = f"{ssh_bin} -p {port} -i {key_path} -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR root@{host}"
        
        logger.info(f"Transferring file via SSH Pipe...")
        
        try:
            with open(local_path, 'rb') as f:
                file_content = f.read()
                
            cmd = f"{ssh_base} 'cat > \"{remote_path}\"'"
            
            result = subprocess.run(cmd, input=file_content, shell=True, capture_output=True)
            
            if result.returncode == 0:
                logger.info("File transfer successful (SSH Pipe).")
                return True
            else:
                logger.error(f"SSH Pipe Failed. Return Code: {result.returncode}")
                logger.error(f"STDERR: {result.stderr.decode('utf-8', errors='ignore')}")
                return False
        except Exception as e:
            logger.error(f"SSH Pipe Exception: {e}")
            return False


