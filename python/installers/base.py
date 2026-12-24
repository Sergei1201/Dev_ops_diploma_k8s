# Abstract base class. Every installer must implement install() and verify() methods via inheritance

from abc import ABC, abstractmethod 
from python.k8s_manager import K8sManager

class BaseInstaller(ABC):
    # Abstract base for any component installed into a name space

    def __init__(self, k8s: K8sManager, namespace: str):
        self.k8s = k8s
        self.namespace = namespace

    @abstractmethod
    def install(self) -> None:
        pass

    @abstractmethod
    def verify(self) -> bool:
        pass


