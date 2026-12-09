from python.environments.base import BaseEnvironment

class ProdEnvironment(BaseEnvironment):
    name = "prod"
    quota_cpu = "2"
    quota_mem = "4Gi"
    has_database = True


