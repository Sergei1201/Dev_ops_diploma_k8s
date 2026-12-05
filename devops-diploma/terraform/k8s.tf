# Zonal master (cheapest for demonstration), public_ip = false (no public attack surface), two shared nodes with core_fraction = 50 and HDD (lowest cost), nat = false means no public IPs on worker nodes
resource "yandex_kubernetes_cluster" "main" {
	name = "diploma-cluster"
	network_id = yandex_vpc_network.k8s.id
	
	master {
		zonal {
			zone = yandex_vpc_subnet.a.zone
			subnet_id = yandex_vpc_subnet.a.id
		}
		public_ip = false
	}

	service_account_id = yandex_iam_service_account.k8s_sa.id
	node_service_account_id = yandex_iam_service_account.k8s_node_sa.id
	
	release_channel = "STABLE"
}

resource "yandex_kubernetes_node_group" "shared" {
	cluster_id = yandex_kubernetes_cluster.main.id
	name = "node-group-shared"
	version = "1.30"

	instance_template {
		platform_id = "standard-v3"
		resources {
			cores = 2
			memory = 2
			core_fraction = 50
		}
		boot_disk {
			type = "network-hdd"
			size = 13
		}
		network_interface {
			subnet_ids = [yandex_vpc_subnet.a.id]
			nat = false
		}
	}
	
	scale_policy {
		fixed_scale {
			size = 2
		}
	}
}
	
