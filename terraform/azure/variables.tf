
# azure resource group name
variable "resource_group_name" {
  description = "Name of the Azure resource group"
  type        = string
  default     = "luckycloud-rg"
}

# azure hosting region
variable "location" {
  description = "Azure region for hosting LuckyCloud"
  type        = string
  default     = "East US"
}

# web application name
variable "app_name" {
  description = "Globally unique Azure web application name"
  type        = string
  default     = "luckycloud-bigdata31003"
}

# app service pricing tier
variable "sku_name" {
  description = "Azure App Service pricing tier"
  type        = string
  default     = "F1"
}
