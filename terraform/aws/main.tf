
# configure terraform and aws provider
terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# find the latest supported python 3.12 platform
data "aws_elastic_beanstalk_solution_stack" "python" {
  most_recent = true
  name_regex  = "^64bit Amazon Linux 2023 .* running Python 3\\.12$"
}

# create storage for the application package
resource "aws_s3_bucket" "luckycloud" {
  bucket_prefix = "elasticbeanstalk-luckycloud-"
}

# prevent public access to the storage bucket
resource "aws_s3_bucket_public_access_block" "luckycloud" {
  bucket = aws_s3_bucket.luckycloud.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# upload the application package
resource "aws_s3_object" "application" {
  bucket = aws_s3_bucket.luckycloud.id
  key    = "luckycloud-v1.zip"
  source = var.source_bundle
}

# create an iam role for the ec2 instance
resource "aws_iam_role" "ec2_role" {
  name = "luckycloud-ec2-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = {
        Service = "ec2.amazonaws.com"
      }
      Action = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "web_tier" {
  role       = aws_iam_role.ec2_role.name
  policy_arn = "arn:aws:iam::aws:policy/AWSElasticBeanstalkWebTier"
}

resource "aws_iam_instance_profile" "luckycloud" {
  name = "luckycloud-instance-profile"
  role = aws_iam_role.ec2_role.name
}

# create the beanstalk service role
resource "aws_iam_role" "service_role" {
  name = "luckycloud-beanstalk-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = {
        Service = "elasticbeanstalk.amazonaws.com"
      }
      Action = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "health" {
  role       = aws_iam_role.service_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSElasticBeanstalkEnhancedHealth"
}

resource "aws_iam_role_policy_attachment" "updates" {
  role       = aws_iam_role.service_role.name
  policy_arn = "arn:aws:iam::aws:policy/AWSElasticBeanstalkManagedUpdatesCustomerRolePolicy"
}

# create the elastic beanstalk application
resource "aws_elastic_beanstalk_application" "luckycloud" {
  name        = var.app_name
  description = "LuckyCloud Lottery Analytics"
}

# register the application version
resource "aws_elastic_beanstalk_application_version" "luckycloud" {
  name        = "v1"
  application = aws_elastic_beanstalk_application.luckycloud.name
  bucket      = aws_s3_bucket.luckycloud.id
  key         = aws_s3_object.application.key
}

# create the hosting environment
resource "aws_elastic_beanstalk_environment" "luckycloud" {
  name                = "${var.app_name}-env"
  application         = aws_elastic_beanstalk_application.luckycloud.name
  solution_stack_name = data.aws_elastic_beanstalk_solution_stack.python.name
  version_label       = aws_elastic_beanstalk_application_version.luckycloud.name

  setting {
    namespace = "aws:elasticbeanstalk:environment"
    name      = "EnvironmentType"
    value     = "SingleInstance"
  }

  setting {
    namespace = "aws:elasticbeanstalk:environment"
    name      = "ServiceRole"
    value     = aws_iam_role.service_role.name
  }

  setting {
    namespace = "aws:autoscaling:launchconfiguration"
    name      = "IamInstanceProfile"
    value     = aws_iam_instance_profile.luckycloud.name
  }

  setting {
    namespace = "aws:ec2:instances"
    name      = "InstanceTypes"
    value     = var.instance_type
  }

  depends_on = [
    aws_iam_role_policy_attachment.web_tier,
    aws_iam_role_policy_attachment.health,
    aws_iam_role_policy_attachment.updates
  ]

  tags = {
    Project = "LuckyCloud"
    Course  = "Cloud Computing"
  }
}
