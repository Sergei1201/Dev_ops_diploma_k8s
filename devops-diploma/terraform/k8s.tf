# Zonal master (cheapest for demonstration), public_ip = true, two shared nodes with core_fraction = 50 and HDD (lowest cost), nat = false means no public IPs on worker nodes
resource "yandex_kubernetes_cluster" "main" {
	name = "diploma-cluster"
	network_id = yandex_vpc_network.k8s.id
	
	master {
		zonal {
			zone = yandex_vpc_subnet.a.zone
			subnet_id = yandex_vpc_subnet.a.id
		}
		public_ip = false
    security_group_ids = [yandex_vpc_security_group.k8s_allow_all.id]
	}

	service_account_id = yandex_iam_service_account.k8s_sa.id
	node_service_account_id = yandex_iam_service_account.k8s_node_sa.id
	
	release_channel = "STABLE"
}

resource "yandex_kubernetes_node_group" "shared" {
	cluster_id = yandex_kubernetes_cluster.main.id
	name = "node-group-shared"
	version = "1.35"

	instance_template {
		platform_id = "standard-v3"
		resources {
			cores = 2
			memory = 2
			core_fraction = 50
		}
		boot_disk {
			type = "network-hdd"
			size = 30 
		}
		network_interface {
			subnet_ids = [yandex_vpc_subnet.a.id]
			nat = true 
		}
	}
	
	scale_policy {
		fixed_scale {
			size = 2
		}
	}
}
resource "yandex_vpc_security_group" "k8s_allow_all" {
  name        = "k8s-allow-all-tf"
  description = "Allow all traffic for diploma demo"
  network_id  = yandex_vpc_network.k8s.id

  # 1. Allow ALL external ingress
  ingress {
    protocol       = "ANY"
    description    = "Allow all external traffic"
    v4_cidr_blocks = ["0.0.0.0/0"]
    from_port      = 0
    to_port        = 65535
  }

  # 2. MANDATORY: Allow internal cluster traffic (master <-> nodes)
  ingress {
    protocol          = "ANY"
    description       = "Allow internal self traffic"
    predefined_target = "self_security_group"
    from_port         = 0
    to_port           = 65535
  }

  # 3. Allow ALL egress (outbound)
  egress {
    protocol       = "ANY"
    description    = "Allow all egress"
    v4_cidr_blocks = ["0.0.0.0/0"]
    from_port      = 0
    to_port        = 65535
  }
}	
