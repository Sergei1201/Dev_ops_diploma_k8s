# Sensitive = true on the token prevents it from appearing in terraform plan output

variable "yc_token" {
	type = string
	sensitive = true
	description = "Yandex Cloud OAuth token"
}

variable "yc_cloud_id" {
	type = string
	description = "Yandex Cloud cloud ID"
}

variable "yc_folder_id" {
	type = string
	description = "Yandex Cloud folder ID"
}


	
