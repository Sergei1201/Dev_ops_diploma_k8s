# Idempotency is implemented as create() -> replace() on AlreadyExists, apply_template() renders Jinja2 and applies each document. This is how environment-specific values are injected without duplicating YAML

from cloudcoild.client import Config
import cloudcoil.models.kubernetes as k8s
import yaml
from jinja2 import Template

class K8sManager:
    # Manages Kubernetes resources through cloudcoild's client"

    def __init__(self, kubeconfig_path: str = "~/.kube/config"):
        self._config = Config(kubeconfig=kubeconfig_path)

    def create_namespace(self, name: str) -> None:
        ns = k8s.core.v1.Namespace(metadata=dict(name=name))
        try:
            ns.create()
            print(f"Namespace '{name}' has been created.")
        except Exception as e:
            if "AlreadyExists" in str(e):
                print(f"Namespace '{name}' already exists, skipping.")
            else:
                raise

    def apply(self, manifest: dict) -> None:
        # Create or replace a resource idempotently

        from cloudcoil import resources
        resource = resources.from_dict(manifest)
        try:
            resource.create()
        except Exception as e: 
            if "AlreadyExists" in str(e):
                resource.replace()
            else:
                raise

    def apply_template(self, template_path: str, context: dict) -> None:
        # Render a Jinja2 template and apply all resulting documents

        with open(template_path) as f:
            rendered = Template(f.read()).render(**context)
        for doc in yaml.safe_load_all(rendered):
            if doc:
                self.apply(doc)

