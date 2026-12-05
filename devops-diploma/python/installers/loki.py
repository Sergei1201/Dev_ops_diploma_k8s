# Persistence.enabled = false and 24h retention keep Loki running without PVC costs. Promtail collects logs from all pods in the namespace

import subprocess
from python.installers.base import BaseInstaller

class LokiInstaller(BaseInstaller):
    # Installs Loki + Promtail with 24h retention, no PVC (cost-minimized)

    def install(self) -> None:
        subprocess.run(
                ["helm", "repo", "add", "grafana", "https://grafana.github.io/helm-charts"],
                check=False, capture_output=True
                )
        subprocess.run(["helm", "repo", "update"], check=True, capture_output=True)
        subprocess.run(
                ["helm", "upgrade", "--install", f"loki-{self.namespace}",
                 "grafana/loki-stack",
                 "--namespace", self.namespace,
                 "--set", "promtail.enabled=true",
                 "--set", "loki.persistence.enabled=false",
                 "--set", "loki.config.table_manager.retention_deletes_enabled=true",
                 "--set", "loki.config.table_manager.retention_period=24h",
                 "--set", "loki.resources.requests.cpu=50m",
                 "--set", "loki.resources.requests.memory=128Mi",
                 "--wait"],
                check=True
                )
        print(f"Loki installed in {self.namespace} (retention: 24h). ")

    def verify(self) -> bool:
        from cloudcoil.models.kubernetes import apps
        sts = apps.v1.Statefulset.list(namespace=self.namespace)
        loki = [s for s in sts if "loki" in s.metadata.name]
        return len(loki) > 0 and loki[0].status.ready_replicas > 0

