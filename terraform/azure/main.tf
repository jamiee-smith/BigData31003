
# configure terraform and the azure provider
terraform {
  required_version = ">= 1.6.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
}

provider "azurerm" {
  features {}
}

# create the resource group
resource "azurerm_resource_group" "luckycloud" {
  name     = var.resource_group_name
  location = var.location
}

# create the app service plan
resource "azurerm_service_plan" "luckycloud" {
  name                = "luckycloud-plan"
  resource_group_name = azurerm_resource_group.luckycloud.name
  location            = azurerm_resource_group.luckycloud.location

  os_type  = "Linux"
  sku_name = var.sku_name
}

# create the python web application
resource "azurerm_linux_web_app" "luckycloud" {
  name                = var.app_name
  resource_group_name = azurerm_resource_group.luckycloud.name
  location            = azurerm_resource_group.luckycloud.location
  service_plan_id     = azurerm_service_plan.luckycloud.id

  https_only = true

  site_config {
    always_on = false

    application_stack {
      python_version = "3.12"
    }

    app_command_line = "gunicorn --bind=0.0.0.0:8000 --timeout 120 app:app"
  }

  app_settings = {
    SCM_DO_BUILD_DURING_DEPLOYMENT = "true"
  }

  tags = {
    Project     = "LuckyCloud"
    Course      = "Cloud Computing"
    Environment = "Education"
  }
}
