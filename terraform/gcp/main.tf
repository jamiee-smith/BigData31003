
# configure terraform and google cloud provider
terraform {
  required_version = ">= 1.6.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 7.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# enable the cloud run api
resource "google_project_service" "cloud_run" {
  service            = "run.googleapis.com"
  disable_on_destroy = false
}

# enable artifact registry
resource "google_project_service" "artifact_registry" {
  service            = "artifactregistry.googleapis.com"
  disable_on_destroy = false
}

# create a container image repository
resource "google_artifact_registry_repository" "luckycloud" {
  location      = var.region
  repository_id = "luckycloud"
  description   = "LuckyCloud container images"
  format        = "DOCKER"

  depends_on = [
    google_project_service.artifact_registry
  ]
}

# create the cloud run application
resource "google_cloud_run_v2_service" "luckycloud" {
  name     = var.app_name
  location = var.region

  deletion_protection = false
  ingress             = "INGRESS_TRAFFIC_ALL"

  # allow public website access
  invoker_iam_disabled = true

  template {
    scaling {
      min_instance_count = 0
      max_instance_count = 2
    }

    containers {
      image = var.container_image

      ports {
        container_port = 8080
      }

      resources {
        limits = {
          cpu    = "1"
          memory = "512Mi"
        }
      }
    }
  }

  depends_on = [
    google_project_service.cloud_run,
    google_artifact_registry_repository.luckycloud
  ]
}
