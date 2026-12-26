terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.50, < 7.0"
    }
  }
}

variable "repository" {
  type        = string
  description = "Name of the ECR repository in the caller's AWS region."
  default     = "canary-gate"
}

resource "aws_ecr_repository" "gate" {
  name                 = var.repository
  image_tag_mutability = "IMMUTABLE"
  force_delete         = false

  image_scanning_configuration {
    scan_on_push = true
  }
}

output "repository_url" {
  description = "ECR push destination for separately approved releases."
  value       = aws_ecr_repository.gate.repository_url
}
