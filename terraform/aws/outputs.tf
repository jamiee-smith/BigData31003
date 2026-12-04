
output "website_url" {
  description = "Elastic Beanstalk website URL"
  value       = "http://${aws_elastic_beanstalk_environment.luckycloud.cname}"
}

output "environment_name" {
  description = "Elastic Beanstalk environment"
  value       = aws_elastic_beanstalk_environment.luckycloud.name
}

output "storage_bucket" {
  description = "Application storage bucket"
  value       = aws_s3_bucket.luckycloud.id
}
