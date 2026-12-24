# --server-side apply is required for K8s 1.29+ compatibility with the large CNPG CRD bundle
import subprocess
from python.installers.base import BaseInstaller

class CNPGInstaller(BaseInstaller):
    # Installs the CloudNativePG operator cluster-wide

    def install(self) -> None:
        subprocess.run(
                ["kubectl", "apply", "--server-side", "-f", "https://raw.githubusercontent.com/cloudnative-pg/cloudnative-pg/release-1.24/releases/cnpg-1.24.4.yaml"],
                check=True
                )
        print("CloudNativePG operator installed.")

    def verify(self) -> bool:
        from cloudcoil.models.kubernetes import apps
        deps = apps.v1.Deployment.list(namespace="cnpg-system")
        return len(deps) > 0 and all(d.status.ready_replicas == d.spec.replicas for d in deps)

