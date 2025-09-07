output "api_gateway_url" {
  description = "API Gateway URL"
  value       = "https://${aws_api_gateway_rest_api.main.id}.execute-api.${data.aws_region.current.name}.amazonaws.com/${aws_api_gateway_stage.main.stage_name}"
}

output "cloudfront_domain" {
  description = "CloudFront distribution domain"
  value       = aws_cloudfront_distribution.frontend.domain_name
}

output "s3_bucket_name" {
  description = "S3 bucket name for frontend"
  value       = aws_s3_bucket.frontend.bucket
}

output "cognito_user_pool_id" {
  description = "Cognito User Pool ID"
  value       = aws_cognito_user_pool.main.id
}

output "cognito_user_pool_client_id" {
  description = "Cognito User Pool Client ID"
  value       = aws_cognito_user_pool_client.main.id
}

output "cognito_identity_pool_id" {
  description = "Cognito Identity Pool ID"
  value       = aws_cognito_identity_pool.main.id
}

output "eventbridge_bus_name" {
  description = "EventBridge custom bus name"
  value       = aws_cloudwatch_event_bus.ecommerce.name
}

output "dynamodb_tables" {
  description = "DynamoDB table names"
  value = {
    products  = aws_dynamodb_table.products.name
    orders    = aws_dynamodb_table.orders.name
    cart      = aws_dynamodb_table.cart.name
    inventory = aws_dynamodb_table.inventory.name
  }
}

output "lambda_functions" {
  description = "Lambda function names"
  value = {
    products_api         = aws_lambda_function.products_api.function_name
    orders_api          = aws_lambda_function.orders_api.function_name
    cart_api            = aws_lambda_function.cart_api.function_name
    order_processor     = aws_lambda_function.order_processor.function_name
    inventory_manager   = aws_lambda_function.inventory_manager.function_name
    notification_service = aws_lambda_function.notification_service.function_name
  }
}

output "sns_topic_arn" {
  description = "SNS topic ARN for notifications"
  value       = aws_sns_topic.notifications.arn
}