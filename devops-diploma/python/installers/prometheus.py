# Retention = 1d and persistentVolume.enabled = false eliminate PVC costs (enough for the project)

import subprocess
from python.installers.base import BaseInstaller

class PrometheusInstaller(BaseInstaller):
    """Installs Prometheus with 1-day retention, no PVC (cost-minimized)."""

    def install(self) -> None:
        subprocess.run(
            ["helm", "repo", "add", "prometheus-community",
             "https://prometheus-community.github.io/helm-charts"],
            check=False, capture_output=True
        )
        subprocess.run(["helm", "repo", "update"], check=True, capture_output=True)

        subprocess.run(
            ["helm", "upgrade", "--install", f"prometheus-{self.namespace}",
             "prometheus-community/prometheus",
             "--namespace", self.namespace,
             "--set", "server.retention=1d",
             "--set", "server.persistentVolume.enabled=false",
             "--set", "server.resources.requests.memory=50Mi",
             "--set", "server.resources.limits.memory=150Mi",
             "--set", "alertmanager.enabled=false",
             "--set", "prometheus-pushgateway.enabled=false",
             "--set", "prometheus-node-exporter.enabled=false",
             "--set", "kube-state-metrics.enabled=false"],
            check=True
        )
        print(f"Prometheus installed in {self.namespace} (retention: 1d).")

    def verify(self) -> bool:
        from cloudcoil.models.kubernetes import apps
        deps = apps.v1.Deployment.list(namespace=self.namespace)
        prom = [d for d in deps if "prometheus" in d.metadata.name and "server" in d.metadata.name]
        return len(prom) > 0 and prom[0].status.ready_replicas > 0
