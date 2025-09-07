terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# Data sources
data "aws_caller_identity" "current" {}
data "aws_region" "current" {}

# Random suffix for unique resource names
resource "random_id" "suffix" {
  byte_length = 4
}

locals {
  project_name = "ecommerce-serverless"
  environment  = var.environment
  common_tags = {
    Project     = local.project_name
    Environment = local.environment
    ManagedBy   = "terraform"
  }
}

# Modules
module "s3_cloudfront" {
  source = "./infrastructure/modules/s3-cloudfront"
  
  project_name = local.project_name
  environment  = local.environment
  common_tags  = local.common_tags
  random_suffix = random_id.suffix.hex
}

module "cognito" {
  source = "./infrastructure/modules/cognito"
  
  project_name = local.project_name
  environment  = local.environment
  common_tags  = local.common_tags
  cloudfront_domain = module.s3_cloudfront.cloudfront_domain
}

module "dynamodb" {
  source = "./infrastructure/modules/dynamodb"
  
  project_name = local.project_name
  environment  = local.environment
  common_tags  = local.common_tags
}

module "eventbridge" {
  source = "./infrastructure/modules/eventbridge"
  
  project_name = local.project_name
  environment  = local.environment
  common_tags  = local.common_tags
}

module "sns" {
  source = "./infrastructure/modules/sns"
  
  project_name = local.project_name
  environment  = local.environment
  common_tags  = local.common_tags
}

module "lambda" {
  source = "./infrastructure/modules/lambda"
  
  project_name = local.project_name
  environment  = local.environment
  common_tags  = local.common_tags
  
  # Dependencies
  dynamodb_tables = module.dynamodb.tables
  eventbridge_bus = module.eventbridge.event_bus
  sns_topic_arn   = module.sns.topic_arn
}

module "api_gateway" {
  source = "./infrastructure/modules/api-gateway"
  
  project_name = local.project_name
  environment  = local.environment
  common_tags  = local.common_tags
  cors_allowed_origins = var.cors_allowed_origins
  
  # Dependencies
  cognito_user_pool_arn = module.cognito.user_pool_arn
  lambda_functions      = module.lambda.functions
}