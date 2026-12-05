apiVersion: v1
kind: ResourceQuota
metadata:
  name: namespace-quota
  namespace: {{ ENV_NAMESPACE }}
spec:
  hard:
    requests.cpu: {{ QUOTA_CPU }}
    requests.memory: {{ QUOTA_MEM }}
    limits.cpu: {{ QUOTA_CPU_LIMIT }}
    limits.memory: {{ QUOTA_MEM_LIMIT }}
    persistentvolumeclaims: "2"
    count/deployments.apps: "5"
    count/statefulsets.apps: "2"

