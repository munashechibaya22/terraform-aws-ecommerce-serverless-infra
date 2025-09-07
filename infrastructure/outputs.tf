output "api_gateway_url" {
  description = "API Gateway URL"
  value       = module.api_gateway.api_url
}

output "cloudfront_domain" {
  description = "CloudFront distribution domain"
  value       = module.s3_cloudfront.cloudfront_domain
}

output "s3_bucket_name" {
  description = "S3 bucket name for frontend"
  value       = module.s3_cloudfront.bucket_name
}

output "cognito_config" {
  description = "Cognito configuration for frontend"
  value = {
    user_pool_id      = module.cognito.user_pool_id
    client_id         = module.cognito.client_id
    identity_pool_id  = module.cognito.identity_pool_id
  }
}

output "eventbridge_bus_name" {
  description = "EventBridge custom bus name"
  value       = module.eventbridge.event_bus_name
}

output "dynamodb_tables" {
  description = "DynamoDB table names"
  value       = module.dynamodb.table_names
}

output "lambda_functions" {
  description = "Lambda function names"
  value       = module.lambda.function_names
}