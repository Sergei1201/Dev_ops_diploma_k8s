# Every Terraform operation is a method. Credentials come from environment variables set in run.sh. get_kubeconfig method retrieves endpoint and CA certificate

import subprocess
import os
from pathlib import Path

class TerraformRunner:
    # Encapsulates Terraform lifecycle
    
    def __init__(self, workdir: str = "terraform"):
       self.workdir = Path(workdir).resolve()
       self.env = os.environ.copy()

    def _run(self, *args: str) -> subprocess.CompletedProcess:
        result = subprocess.run(
                ["terraform"] + list(args), cwd=self.workdir, env=self.env, caputure_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"Terraform {' '.join(args)} failed:\n{result.stderr}")
        return result

    def init(self) -> None:
        self._run("init", "-upgrade")

    def apply(self) -> None:
        self._run("apply", "-auto-approve")

    def output(self, name: str) -> str:
        return self._run("output", "-raw", name).stdout.strip()

    def get_kubeconfig(self) -> tuple[str, str]:
        return self.output("cluster_endpoint"), self.output("cluster_ca_certificate")



