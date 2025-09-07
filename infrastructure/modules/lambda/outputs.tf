output "functions" {
  description = "Lambda functions"
  value = {
    products_api         = aws_lambda_function.products_api
    orders_api          = aws_lambda_function.orders_api
    cart_api            = aws_lambda_function.cart_api
    order_processor     = aws_lambda_function.order_processor
    inventory_manager   = aws_lambda_function.inventory_manager
    notification_service = aws_lambda_function.notification_service
  }
}

output "function_names" {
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