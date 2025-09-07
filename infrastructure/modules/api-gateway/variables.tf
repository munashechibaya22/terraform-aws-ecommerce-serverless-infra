variable "project_name" {
  description = "Project name"
  type        = string
}

variable "environment" {
  description = "Environment name"
  type        = string
}

variable "common_tags" {
  description = "Common tags"
  type        = map(string)
}

variable "cors_allowed_origins" {
  description = "CORS allowed origins"
  type        = list(string)
}

variable "cognito_user_pool_arn" {
  description = "Cognito User Pool ARN"
  type        = string
}

variable "lambda_functions" {
  description = "Lambda functions"
  type = object({
    products_api = object({
      function_name = string
      invoke_arn    = string
    })
    orders_api = object({
      function_name = string
      invoke_arn    = string
    })
    cart_api = object({
      function_name = string
      invoke_arn    = string
    })
  })
}