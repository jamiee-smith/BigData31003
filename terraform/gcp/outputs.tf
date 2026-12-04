
output "website_url" {
  description = "Cloud Run website URL"
  value       = google_cloud_run_v2_service.luckycloud.uri
}

output "artifact_repository" {
  description = "Container image repository"
  value       = google_artifact_registry_repository.luckycloud.name
}
