
variable "project_id" {
  description = "Google Cloud project ID"
  type        = string
}

variable "region" {
  description = "Google Cloud hosting region"
  type        = string
  default     = "us-central1"
}

variable "app_name" {
  description = "Cloud Run service name"
  type        = string
  default     = "luckycloud"
}

variable "container_image" {
  description = "Artifact Registry URL of the LuckyCloud image"
  type        = string
}
