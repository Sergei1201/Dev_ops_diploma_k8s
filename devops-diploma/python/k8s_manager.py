# Idempotency is implemented as create() -> replace() on AlreadyExists, apply_template() renders Jinja2 and applies each document. This is how environment-specific values are injected without duplicating YAML

import subprocess
from jinja2 import Template
import yaml

class K8sManager:
    """Manages Kubernetes resources by wrapping kubectl commands."""

    def __init__(self, kubeconfig_path: str = "~/.kube/config"):
        self.kubeconfig_path = kubeconfig_path

    def _run_kubectl(self, args: list, input_data: str = None) -> subprocess.CompletedProcess:
        # Always pass the --kubeconfig flag to kubectl
        cmd = ["kubectl", "--kubeconfig", self.kubeconfig_path] + args
        result = subprocess.run(cmd, input=input_data, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"kubectl {' '.join(args)} failed:\n{result.stderr}")
        return result

    def create_namespace(self, name: str) -> None:
        # Catch the 'AlreadyExists' error gracefully so the script can be re-run
        result = subprocess.run(
            ["kubectl", "--kubeconfig", self.kubeconfig_path, "create", "namespace", name],
            capture_output=True, text=True
        )
        if result.returncode != 0 and "AlreadyExists" not in result.stderr:
            raise RuntimeError(f"Failed to create namespace {name}:\n{result.stderr}")
        print(f"Namespace '{name}' created or already exists.")

    def apply(self, manifest: dict) -> None:
        """Apply a single dictionary manifest."""
        yaml_string = yaml.dump(manifest)
        self._run_kubectl(["apply", "-f", "-"], input_data=yaml_string)

    def apply_template(self, template_path: str, context: dict) -> None:
        """Render a Jinja2 template and apply all resulting documents via kubectl stdin."""
        with open(template_path) as f:
            rendered = Template(f.read()).render(**context)
       
        # Pass the rendered string directly to kubectl via stdin (-f -)
        # This properly handles multi-document YAML files (---)
        self._run_kubectl(["apply", "-f", "-"], input_data=rendered)
