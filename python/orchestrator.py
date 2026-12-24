import os
import argparse
import base64
import subprocess
import time
from pathlib import Path

from python.tunnel import setup_tunnel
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


# ---------------------------------------------------------------------------
# Helpers for resilient operator installation
# ---------------------------------------------------------------------------
def wait_for_webhook(kubeconfig: str, namespace: str, service_name: str,
                     timeout: int = 600) -> None:
    """Block until the webhook Service has at least one ready endpoint.

    Kubernetes operators (ESO, CNPG) register their ValidatingWebhookConfiguration
    immediately on Helm install, but the webhook Pod takes time to pull its image
    and become Ready. Until the Service has at least one endpoint, applying any
    webhook-validated resource fails with:
      "Internal error occurred: failed calling webhook ...:
       no endpoints available for service"
    """
    start = time.time()
    print(f"    [wait] webhook {namespace}/{service_name}...")
    while True:
        elapsed = int(time.time() - start)
        if elapsed > timeout:
            raise RuntimeError(
                f"Webhook {namespace}/{service_name} did not become ready within "
                f"{timeout}s. Inspect: kubectl get pods -n {namespace}"
            )
        result = subprocess.run(
            ["kubectl", "--kubeconfig", kubeconfig, "get", "endpoints",
             service_name, "-n", namespace,
             "-o", "jsonpath={.subsets[*].addresses[*].ip}"],
            capture_output=True, text=True
        )
        ips = result.stdout.strip() if result.returncode == 0 else ""
        if ips:
            print(f"    [ok] {service_name} ready after {elapsed}s "
                  f"(endpoints: {ips})")
            return
        if elapsed > 0 and elapsed % 30 < 4:
            print(f"    [..] {service_name} not ready yet ({elapsed}s)")
        time.sleep(3)


def apply_with_retry(k8s: K8sManager, template_path: str, context: dict,
                     max_attempts: int = 5, delay: int = 10) -> None:
    """Apply a template, retrying on transient webhook errors.

    Even after wait_for_webhook succeeds, the webhook Pod can briefly become
    unready (image re-pull, OOM restart on small nodes). Retrying makes the
    orchestrator resilient to those transient failures.
    """
    last_err = None
    for attempt in range(1, max_attempts + 1):
        try:
            k8s.apply_template(template_path, context)
            return
        except Exception as e:
            last_err = e
            first_line = str(e).splitlines()[0] if str(e) else "unknown error"
            if attempt < max_attempts:
                print(f"    [retry {attempt}/{max_attempts}] {first_line}")
                time.sleep(delay)
    raise last_err


def create_sa_creds_secret(kubeconfig: str,
                           key_path: str = "/tmp/sa-key.json") -> None:
    """Create or update the ESO auth secret 'sa-creds' idempotently.

    We use `kubectl apply` instead of `kubectl create` so re-runs do not fail
    with "already exists".
    """
    with open(key_path, "rb") as f:
        key_b64 = base64.b64encode(f.read()).decode()
    secret_yaml = (
        "apiVersion: v1\n"
        "kind: Secret\n"
        "metadata:\n"
        "  name: sa-creds\n"
        "  namespace: external-secrets-operator-space\n"
        "type: Opaque\n"
        "data:\n"
        f"  key: {key_b64}\n"
    )
    result = subprocess.run(
        ["kubectl", "--kubeconfig", kubeconfig, "apply", "-f", "-"],
        input=secret_yaml, text=True, capture_output=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"Failed to apply sa-creds secret:\n{result.stderr}")
    print("    [ok] sa-creds secret applied")


# ---------------------------------------------------------------------------
# Main orchestration
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", action="append", choices=ENV_MAP.keys(),
                        required=True)
    parser.add_argument("--terraform-dir", default="terraform")
    parser.add_argument("--kubeconfig", default="~/.kube/config")
    args = parser.parse_args()

    lockbox_secret_id = os.environ["YC_LOCKBOX_SECRET_ID"]

    # --- Step 1: Terraform ------------------------------------------------
    print("[1/3] Applying Terraform...")
    tf = TerraformRunner(workdir=args.terraform_dir)
    tf.init()
    tf.apply()

    # --- Step 2: Kubeconfig + SSH tunnel ----------------------------------
    print("[2/3] Setting up kubeconfig and SSH tunnel...")
    subprocess.run(
        ["yc", "managed-kubernetes", "cluster", "get-credentials",
         "diploma-cluster", "--internal", "--force"],
        check=True
    )
    setup_tunnel()

    # --- Step 3: Provision environments -----------------------------------
    print("[3/3] Provisioning environments...")
    k8s = K8sManager(args.kubeconfig)

    # 3a. Generate ESO service account key
    print("[*] Generating ESO service account key...")
    if os.path.exists("/tmp/sa-key.json"):
        os.remove("/tmp/sa-key.json")
    subprocess.run(
        ["yc", "iam", "key", "create",
         "--service-account-name", "eso-sa",
         "--output", "/tmp/sa-key.json"],
        check=True
    )

    # 3b. Install cluster-wide operators
    print("[*] Installing cluster-wide operators...")
    ESOInstaller(k8s, "").install()
    CNPGInstaller(k8s, "").install()

    # 3c. Wait for operator webhooks to register endpoints.
    #     Without this, applying the ExternalSecret / CNPG Cluster fails
    #     with "no endpoints available for service".
    print("[*] Waiting for operator webhooks to become ready...")
    wait_for_webhook(args.kubeconfig,
                     "external-secrets-operator-space",
                     "external-secrets-webhook")
    wait_for_webhook(args.kubeconfig,
                     "cnpg-system",
                     "cnpg-webhook-service")

    # 3d. Apply ESO auth secret (idempotent) and ClusterSecretStore
    print("[*] Creating ESO auth secret (sa-creds)...")
    create_sa_creds_secret(args.kubeconfig, "/tmp/sa-key.json")

    print("[*] Applying ClusterSecretStore...")
    apply_with_retry(k8s, "python/manifests/store.yaml", {})

    # 3e. Provision each environment
    print("[*] Provisioning environments...")
    for env_name in args.env:
        EnvClass = ENV_MAP[env_name]
        env = EnvClass(k8s, lockbox_secret_id)
        env.provision()

    print("All done.")


if __name__ == "__main__":
    main()
