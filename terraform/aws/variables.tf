
variable "aws_region" {
  description = "AWS hosting region"
  type        = string
  default     = "us-east-1"
}

variable "app_name" {
  description = "Elastic Beanstalk application name"
  type        = string
  default     = "luckycloud"
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.micro"
}

variable "source_bundle" {
  description = "Path to the packaged application"
  type        = string
  default     = "../../luckycloud-aws.zip"
}
