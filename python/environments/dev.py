from python.environments.base import BaseEnvironment

class DevEnvironment(BaseEnvironment):
    name = "dev"
    quota_cpu = "500m"
    quota_mem = "1Gi"
    has_database = False


