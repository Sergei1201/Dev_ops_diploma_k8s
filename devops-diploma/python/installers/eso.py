# ESO is installed once for the whole cluster, auth.json=/tmp/sa-key.json is the service account authorized key created beforehand via yc iam key create
import subprocess
import shutil
import os
from python.installers.base import BaseInstaller

class ESOInstaller(BaseInstaller):
    """Installs External Secrets Operator with Yandex Lockbox provider."""
   
    def install(self) -> None:
        eso_namespace = "external-secrets-operator-space"
        local_dir = "./external-secrets"
       
        # 1. Cleanup: remove the existing folder if it exists to ensure idempotency
        if os.path.exists(local_dir):
            print(f"Cleaning up existing directory: {local_dir}")
            shutil.rmtree(local_dir)
           
        # 2. Pull and untar the chart from Yandex Cloud OCI registry
        print("Pulling ESO chart from Yandex Cloud registry...")
        subprocess.run(
            ["helm", "pull",
             "oci://cr.yandexcloud.kz/yc-marketplace/yandex-cloud/external-secrets/charts/external-secrets",
             "--version", "2.5.0-2",
             "--untar"],
            check=True
        )
       
        # 3. Install from the local directory
        print(f"Installing ESO into namespace {eso_namespace}...")
        subprocess.run(
            ["helm", "upgrade", "--install", "external-secrets",
             local_dir,
             "--namespace", eso_namespace,
             "--create-namespace",
             "--set-file", "auth.json=/tmp/sa-key.json",
             "--wait"],
            check=True
        )
        print(f"ESO successfully installed in {eso_namespace}.")

    def verify(self) -> bool:
        """Verify that the ESO deployments are running."""
        from cloudcoil.models.kubernetes import apps
        try:
            deps = apps.v1.Deployment.list(namespace="external-secrets-operator-space")
            # Check if there are deployments and if all of them have ready replicas
            if not deps:
                return False
            return all(d.status.ready_replicas == d.spec.replicas for d in deps)
        except Exception as e:
            print(f"Error verifying ESO: {e}")
            return False
