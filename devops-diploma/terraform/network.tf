# One subnet in one AZ because the master is zonal and all nodes are in the same zone. It's the minimum network footprint
resource "yandex_vpc_network" "k8s" {
	name= "k8s-network"
}

resource "yandex_vpc_subnet" "a" {
	network_id = yandex_vpc_network.k8s.id
	name = "subnet-a"
	zone = "ru-central1-a"
	v4_cidr_blocks = ["10.1.0.0/24"]
}


