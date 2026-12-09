from python.tunnel import setup_tunnel
import argparse
import os
import base64
from pathlib import Path

from python.terraform_runner import TerraformRunner
from python.k8s_manager import K8sManager
from python.environments.dev import DevEnvironment
from python.environments.stage import StageEnvironment
from python.environments.prod import ProdEnvironment
from python.installers.eso import ESOInstaller
from python.installers.cnpg import CNPGInstaller
ENV_MAP = {
        "dev": DevEnvironment,
        "stage": StageEnvironment,
        "prod": ProdEnvironment,
        }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", action="append", choices=ENV_MAP.keys(), required=True)
    parser.add_argument("--terraform-dir", default="terraform")
    # parser.add_argument("--kubeconfig", default="/.kube/config")
    parser.add_argument("--kubeconfig", default="/.kube/config")
    args = parser.parse_args()
    setup_tunnel()

    lockbox_secret_id = os.environ["YC_LOCKBOX_SECRET_ID"]

    # Step 1. Terraform
    print("[1/3] Applying Terraform...")
    tf = TerraformRunner(workdir=args.terraform_dir)
    tf.init()
    tf.apply()

    # Step 2. Kubeconfig
#    print("[2/3] Writing kubeconfig...")
#    endpoint, ca_cert = tf.get_kubeconfig()
#    kubeconfig = f"""
#apiVersion: v1
#kind: Config
#clusters:
#- cluster:
#     server: {endpoint}
#     certificate-authority-data: {base64.b64encode(ca_cert.encode()).decode()}
#  name: yandex
#contexts:
#- context:
#    cluster: yandex
#    user: yandex
#  name: yandex
#current-context: yandex
#users:
#- name: yandex
#  user:
#    token: {os.environ['YC_IAM_TOKEN']}
#"""
 #   Path(args.kubeconfig).expanduser().write_text(kubeconfig)

    # Step 3. Provision environments
    print("[3/3] Provisioning environments...")
    k8s = K8sManager(args.kubeconfig)

    # Cluster-wide operators
    ESOInstaller(k8s, "").install()
    CNPGInstaller(k8s, "").install()

    # Provisioning environments
    for env_name in args.env:
        EnvClass = ENV_MAP[env_name]
        env = EnvClass(k8s, lockbox_secret_id)
        env.provision()
    print("All done.")

if __name__ == "__main__":
    main()


    
