#!/usr/bin/env bash

# run.sh - single consolidated bash entrypoint which performs these tasks:
# 1. Validates required environment variables
# 2. Installs Python dependencies
# 3. Invokes the Python orchestrator (which handles the rest of work)
#

set -euo pipefail

# ------- Auto-refresh YC iam token --------
export YC_TOKEN=$(yc iam create-token)
export TF_VAR_yc_token="$YC_TOKEN"
export YC_IAM_TOKEN=$(yc iam create-token)

: "${YC_TOKEN:?YC_TOKEN is required (YC OAuth token)}"
: "${YC_CLOUD_ID:?YC_CLOUD_ID is required (cloud ID)}"
: "${YC_FOLDER_ID:?YC_FOLDER_ID is required (folder ID)}"
: "${YC_IAM_TOKEN:?YC_IAM_TOKEN is required (IAM token for kubeconfig)}"
: "${YC_LOCKBOX_SECRET_ID:?YC_LOCKBOX_SECRET_ID is required (lockbox secret)}"

echo "=== DevOps K8 Diploma Deployment ==="
echo "Cloud ID: ${YC_CLOUD_ID}"
echo "Folder ID: ${YC_FOLDER_ID}"
echo "Environments: dev, stage, prod"
echo ""

# ----- Installing Python dependencies -----

echo "[*] Installing Python dependencies..."
pip install -r requirements.txt --quiet
echo "[*] Dependencies installed."
echo ""

# ----- Starting Python orchestrator -----

echo "[*] Starting Python orchestrator..."
python -m python.orchestrator \
	--env dev \
	--env stage \
	--env prod \
	--terraform-dir terraform \
	--kubeconfig "${HOME}/.kube/config"

echo ""
echo "=== Deployment of K8s cluster and app complete ==="
echo ""
echo " Access Grafana (run in separate terminals):"
echo " kubectl port-forward -n dev svc/grafana-dev 3000:80"
echo " kubectl port-forward -n stage svc/grafana-stage 3001:80"
echo " kubectl port-forward -n prod svc/grafana-prod 3002:80"
echo ""
echo "To destroy all of the resources you've created run these commands:"
echo " cd terraform && terraform destroy --auto-approve"




