# Service.type=ClusterIP means no LoadBalancer and no public IP charges. Access during demonstration via kubectl port-forward

import subprocess
from python.installers.base import BaseInstaller

class GrafanaInstaller(BaseInstaller):
    # Installs Grafana as ClusterIP - access via port-forward, no LoadBalander to reduce costs for the project

    def install(self) -> None:
        subprocess.run(
                ["helm", "repo", "add", "grafana", "https://grafana.github.io/helm-charts"],
                check=False, capture_output=True
                )
        subprocess.run(["helm", "repo", "update"], check=True, capture_output=True)
        subprocess.run(
                ["helm", "upgrade", "--install", f"grafana-{self.namespace}",
                 "grafana/grafana",
                 "--namespace", self.namespace,
                 "--set", "persistence.enabled=false",
                 "--set", "service.type=ClusterIP",
                 "--set", "resources.requests.cpu=25m",
                 "--set", "resources.requests.memory=64Mi",
                 "--set", "resources.limits.cpu=100m",
                 "--set", "resources.limits.memory=128Mi",
                 "--wait"],
                check=True
                )
        print(f"Grafana installed in {self.namespace} (ClusterIP, port-forward access). ")

    def verify(self) -> bool:
        from cloudcoil.models.kubernetes import apps
        deps = apps.v1.Deployment.list(namespace=self.namespace)
        graf = [d for d in deps if "grafana" in d.metadata.name]
        return len(graf) > 0 and graf[0].status.ready_replicas > 0

