# ESO is installed once for the whole cluster, auth.json=/tmp/sa-key.json is the service account authorized key created beforehand via yc iam key create
import subprocess
from python.installer.base import BaseInstaller

class ESOInstaller(BaseInstaller):
    # installs external secrets operator with Yandex Lockbox provider

    def install(self) -> None:
        eso_namespace = "external-secrets-operator-space"
        subprocess.run(
                ["helm", "upgrade", "--install", "external-secrets", "oci://cr.yandexcloud.kz/yc-marketplace/yandex-cloud/external-secrets/charts/external-secrets",
                 "--version", "2.5.0-2",
                 "--namespace", eso_namespace,
                 "--create-namespace",
                 "--set-file", "auth.json=/tmp/sa-key.json",
                 "--wait"],
                check=True
                )
        print(f"ESO installed in {eso_namespace}. ")

    def verify(self) -> bool:
        from cloudcoil.models.kubernetes import apps
        deps = apps.v1.Deployment.list(namespace="external-secrets-operator-space")
        return len(deps) > 0 and all(
                d.status.ready_replicas == d.spec.replicas for d in deps
                )

