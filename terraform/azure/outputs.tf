
# display the deployed website url
output "website_url" {
  description = "Public URL of the LuckyCloud application"
  value       = "https://${azurerm_linux_web_app.luckycloud.default_hostname}"
}

# display the resource group name
output "resource_group_name" {
  description = "Azure resource group"
  value       = azurerm_resource_group.luckycloud.name
}

# display the web application name
output "app_name" {
  description = "Azure web application name"
  value       = azurerm_linux_web_app.luckycloud.name
}
