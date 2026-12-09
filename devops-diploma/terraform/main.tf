# Two service accounts are required by Yandex Managed Kubernetes: one for the controle plane, one for the nodes. The editor role at folder scope is the minimum for the prototype

terraform {
	required_providers {
		yandex = {
			source = "yandex-cloud/yandex"
			version = "~> 0.130"
		}
	}
	required_version = ">= 1.5.0"
}

provider "yandex" {
	token = var.yc_token
	cloud_id = var.yc_cloud_id
	folder_id = var.yc_folder_id
	zone = "ru-central1-a"
}

# Cluster service account - manages the K8s controle plane

resource "yandex_iam_service_account" "k8s_sa" {
	name = "k8s-cluster-sa"
	description = " Service account for the Kubernetes cluster control plane"
}

resource "yandex_resourcemanager_folder_iam_member" "k8s_sa_editor" {
	folder_id = var.yc_folder_id
	role = "editor"
	member = "serviceAccount:${yandex_iam_service_account.k8s_sa.id}"
}

# Node service account - lets the worker pull images and report to controle plane

resource "yandex_iam_service_account" "k8s_node_sa" {
	name = "k8s-node-sa"
	description = "Service account for the Kubernetes worker nodes"
}
resource "yandex_resourcemanager_folder_iam_member" "node_sa_editor" {
	folder_id = var.yc_folder_id
	role = "editor"
	member = "serviceAccount:${yandex_iam_service_account.k8s_node_sa.id}"
}
 
