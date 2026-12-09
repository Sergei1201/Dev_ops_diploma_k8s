# Provision() is the template method - it defines the algorithm. Subclasses override only the configuration attributes. The has_database flas is the key differentiator between environments
from abc import ABC
from python.k8s_manager import K8sManager
from python.installers.prometheus import PrometheusInstaller
from python.installers.grafana import GrafanaInstaller
from python.installers.loki import LokiInstaller

class BaseEnvironment(ABC):
    # Abstract environment with shared provisioning logic

    name: str
    quota_cpu: str
    quota_mem: str
    has_database: bool = False

    def __init__(self, k8s: K8sManager, lockbox_secret_id: str):
        self.k8s = k8s
        self.lockbox_secret_id = lockbox_secret_id

    def provision(self) -> None:
        print(f"\n=== Provisioning {self.name} ===")
        self.k8s.create_namespace(self.name)
        
        # Quotas and limits
        self.k8s.apply_template("python/manifests/resource-quota.yaml.tpl", self.context())
        self.k8s.apply_template("python/manifests/limit-range.yaml.tpl", self.context())

        # Network policy
        self.k8s.apply_template("python/manifests/network-policy.yaml.tpl", self.context())

        # Database (prod only)
        if self.has_database:
            self.k8s.apply_template("python/manifests/external-secret.yaml.tpl", self.context())
            self.k8s.apply_template("python/manifests/cnpg-cluster.yaml.tpl", self.context())

        # Application
        self.k8s.apply_template("python/manifests/app-deployment.yaml.tpl", self.context())

        # Monitoring (all environments)
        for installer in [
                PrometheusInstaller(self.k8s, self.name),
                GrafanaInstaller(self.k8s, self.name),
                LokiInstaller(self.k8s, self.name),
                ]:
            installer.install()
            # assert installer.verify(), f"Verificatioin failed for {installer.__class__.__name__}"

        print(f"{self.name} provisioned.")

    def context(self) -> dict:
        # Template variables shared by all manifests
        cpu_limit = str(int(self.quota_cpu.rstrip('m')) * 2) + 'm' if self.quota_cpu.endswith('m') else str(int(self.quota_cpu) * 2)
        mem_limit = str(int(self.quota_mem.rstrip('Gi')) * 2) + 'Gi'
        return {
                "ENV_NAMESPACE": self.name,
                "QUOTA_CPU": self.quota_cpu,
                "QUOTA_MEM": self.quota_mem,
                "QUOTA_CPU_LIMIT": cpu_limit,
                "QUOTA_MEM_LIMIT": mem_limit,
                "LOCKBOX_SECRET_ID": self.lockbox_secret_id,
                }                     
