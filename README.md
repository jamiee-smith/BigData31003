
# LuckyCloud - Lottery Analytics

## Project Overview

LuckyCloud is a Python-based web application for
analyzing historical Mega Millions and Powerball
lottery drawings.

This project was developed for a Cloud Computing
course to demonstrate API integration, data processing,
web development, version control, containerization,
and Infrastructure as Code using Terraform.

## Application Features

- Automatically retrieved historical lottery data
- Latest winning numbers dashboard
- Historical number checker
- Five-ball and six-ball combination matching
- Number frequency leaderboards
- Historical time period filters
- Repeated winning combination analysis
- Cross-lottery comparison
- Shared number frequency analysis

## Technologies

- Python 3.12
- Flask
- Pandas
- Requests
- Gunicorn
- HTML, CSS and JavaScript
- Git and GitHub
- Terraform
- Dockerfile

## Data Sources

Historical drawing data is provided by the
New York State Gaming Commission.

- Mega Millions:
  https://data.ny.gov/resource/5xaw-6ayf.csv

- Powerball:
  https://data.ny.gov/resource/d6yy-54nr.csv

The application caches data for one hour and
requests updated records after the cache expires.

## Running Locally

1. Clone or download the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

   pip install -r requirements.txt

4. Start the application:

   python app.py

5. Open http://127.0.0.1:5001

An internet connection is required to retrieve data.

## Cloud Infrastructure

Terraform configurations are included for three
cloud service providers.

### Microsoft Azure

Directory: terraform/azure/

- Azure Resource Group
- Linux App Service Plan
- Azure App Service
- Python 3.12 runtime

Deployment status: Pending deployment attempt.

### Amazon Web Services

Directory: terraform/aws/

- AWS Elastic Beanstalk
- Amazon EC2
- Amazon S3
- IAM roles and instance profile

Deployment status: Configuration written and
validated, not deployed.

### Google Cloud Platform

Directory: terraform/gcp/

- Google Cloud Run
- Artifact Registry
- Docker container configuration

Deployment status: Configuration written and
validated, not deployed.

## Infrastructure Validation

The Terraform configurations can be checked by
running the following commands within each
provider's directory:

    terraform init
    terraform validate

AWS and GCP require additional account configuration
and application packaging before actual deployment.

## Educational Purpose

LuckyCloud is intended for educational and
statistical analysis purposes only.

Historical lottery frequencies do not predict
future independent lottery drawings.
