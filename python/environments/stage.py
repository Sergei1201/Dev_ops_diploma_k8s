from python.environments.base import BaseEnvironment

class StageEnvironment(BaseEnvironment):
    name = "stage"
    quota_cpu = "1"
    quota_mem = "2Gi"
    has_database = False

