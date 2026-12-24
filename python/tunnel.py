# Setting up a tunnel to securily connect to the cluster (using jump host)

import subprocess
import time
import os
import json
import yaml
from pathlib import Path

def setup_tunnel():
    print("[*] Fetching current IPs from Yandex Cloud...")
   
    # 1. Get the Jump Host public IP
    jump_cmd = ["yc", "compute", "instance", "get", "k8s-jump", "--format", "json"]
    jump_data = json.loads(subprocess.check_output(jump_cmd).decode())
    jump_ip = jump_data["network_interfaces"][0]["primary_v4_address"]["one_to_one_nat"]["address"]
   
    # 2. Get the Master internal IP
    master_cmd = ["yc", "managed-kubernetes", "cluster", "get", "diploma-cluster", "--format", "json"]
    master_data = json.loads(subprocess.check_output(master_cmd).decode())
    master_ip = master_data["master"]["endpoints"]["internal_v4_endpoint"].replace("https://", "")
   
    print(f"[*] Jump Host: {jump_ip} | Master: {master_ip}")
   
    # 3. Kill any existing tunnel on port 16443
    os.system("sudo fuser -k 16443/tcp 2>/dev/null")
   
    # 4. Start the SSH tunnel in the background
    # Note: Replace 'ubuntu' if your jump host user is different
    ssh_cmd = [
        "ssh", "-o", "StrictHostKeyChecking=no",
        "-L", f"16443:{master_ip}:443",
        "-N", "-f", f"yc-user@{jump_ip}"
    ]
    subprocess.run(ssh_cmd, check=True)
    time.sleep(2) # Wait for tunnel to establish
    print("[*] Tunnel established on localhost:16443")
   
    # 5. Update the kubeconfig to use localhost:16443
    config_path = Path.home() / ".kube" / "config"
    if not config_path.exists():
        print("[!] Kubeconfig not found. Please run 'yc managed-kubernetes cluster get-credentials diploma-cluster --internal --force' first.")
        return

    with open(config_path, "r") as f:
        kubeconfig = yaml.safe_load(f)

    # Modify the server URL
    for cluster in kubeconfig.get("clusters", []):
        c = cluster["cluster"]
        if "server" in c:
            c["server"] = "https://127.0.0.1:16443"
            c.pop("insecure-skip-tls-verify", None)
            c["tls-server-name"] = master_ip
            

    with open(config_path, "w") as f:
        yaml.dump(kubeconfig, f, default_flow_style=False)
   
    print("[*] Kubeconfig updated to use the tunnel.")

if __name__ == "__main__":
    setup_tunnel()
