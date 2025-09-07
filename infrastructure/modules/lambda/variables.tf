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

variable "dynamodb_tables" {
  description = "DynamoDB tables"
  type = object({
    products = object({
      name = string
      arn  = string
    })
    orders = object({
      name = string
      arn  = string
    })
    cart = object({
      name = string
      arn  = string
    })
    inventory = object({
      name = string
      arn  = string
    })
  })
}

variable "eventbridge_bus" {
  description = "EventBridge custom bus"
  type = object({
    name = string
    arn  = string
  })
}

variable "sns_topic_arn" {
  description = "SNS topic ARN"
  type        = string
}