# IAM Role for Lambda Functions
resource "aws_iam_role" "lambda_role" {
  name = "${var.project_name}-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })

  tags = var.common_tags
}

resource "aws_iam_role_policy" "lambda_policy" {
  name = "${var.project_name}-lambda-policy"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:*:*:*"
      },
      {
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:PutItem",
          "dynamodb:UpdateItem",
          "dynamodb:DeleteItem",
          "dynamodb:Query",
          "dynamodb:Scan"
        ]
        Resource = [
          var.dynamodb_tables.products.arn,
          var.dynamodb_tables.orders.arn,
          var.dynamodb_tables.cart.arn,
          var.dynamodb_tables.inventory.arn,
          "${var.dynamodb_tables.products.arn}/index/*",
          "${var.dynamodb_tables.orders.arn}/index/*"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "events:PutEvents"
        ]
        Resource = var.eventbridge_bus.arn
      },
      {
        Effect = "Allow"
        Action = [
          "sns:Publish"
        ]
        Resource = var.sns_topic_arn
      }
    ]
  })
}

# Lambda Functions

# Products API Lambda
resource "aws_lambda_function" "products_api" {
  filename         = "${path.module}/../../../src/lambdas/api/products/products.zip"
  function_name    = "${var.project_name}-products-api"
  role            = aws_iam_role.lambda_role.arn
  handler         = "handler.lambda_handler"
  runtime         = "python3.9"
  timeout         = 30

  environment {
    variables = {
      PRODUCTS_TABLE = var.dynamodb_tables.products.name
      EVENT_BUS_NAME = var.eventbridge_bus.name
    }
  }

  depends_on = [data.archive_file.products_zip]
  tags       = var.common_tags
}

# Orders API Lambda
resource "aws_lambda_function" "orders_api" {
  filename         = "${path.module}/../../../src/lambdas/api/orders/orders.zip"
  function_name    = "${var.project_name}-orders-api"
  role            = aws_iam_role.lambda_role.arn
  handler         = "handler.lambda_handler"
  runtime         = "python3.9"
  timeout         = 30

  environment {
    variables = {
      ORDERS_TABLE   = var.dynamodb_tables.orders.name
      CART_TABLE     = var.dynamodb_tables.cart.name
      EVENT_BUS_NAME = var.eventbridge_bus.name
    }
  }

  depends_on = [data.archive_file.orders_zip]
  tags       = var.common_tags
}

# Cart API Lambda
resource "aws_lambda_function" "cart_api" {
  filename         = "${path.module}/../../../src/lambdas/api/cart/cart.zip"
  function_name    = "${var.project_name}-cart-api"
  role            = aws_iam_role.lambda_role.arn
  handler         = "handler.lambda_handler"
  runtime         = "python3.9"
  timeout         = 30

  environment {
    variables = {
      CART_TABLE     = var.dynamodb_tables.cart.name
      PRODUCTS_TABLE = var.dynamodb_tables.products.name
    }
  }

  depends_on = [data.archive_file.cart_zip]
  tags       = var.common_tags
}

# Order Processor Lambda (Event-driven)
resource "aws_lambda_function" "order_processor" {
  filename         = "${path.module}/../../../src/lambdas/events/order-processor/order-processor.zip"
  function_name    = "${var.project_name}-order-processor"
  role            = aws_iam_role.lambda_role.arn
  handler         = "handler.lambda_handler"
  runtime         = "python3.9"
  timeout         = 60

  environment {
    variables = {
      ORDERS_TABLE     = var.dynamodb_tables.orders.name
      INVENTORY_TABLE  = var.dynamodb_tables.inventory.name
      EVENT_BUS_NAME   = var.eventbridge_bus.name
    }
  }

  depends_on = [data.archive_file.order_processor_zip]
  tags       = var.common_tags
}

# Inventory Manager Lambda (Event-driven)
resource "aws_lambda_function" "inventory_manager" {
  filename         = "${path.module}/../../../src/lambdas/events/inventory-manager/inventory-manager.zip"
  function_name    = "${var.project_name}-inventory-manager"
  role            = aws_iam_role.lambda_role.arn
  handler         = "handler.lambda_handler"
  runtime         = "python3.9"
  timeout         = 30

  environment {
    variables = {
      INVENTORY_TABLE = var.dynamodb_tables.inventory.name
      EVENT_BUS_NAME  = var.eventbridge_bus.name
    }
  }

  depends_on = [data.archive_file.inventory_manager_zip]
  tags       = var.common_tags
}

# Notification Service Lambda (Event-driven)
resource "aws_lambda_function" "notification_service" {
  filename         = "${var.project_name}-notification-service"
  function_name    = "${var.project_name}-notification-service"
  role            = aws_iam_role.lambda_role.arn
  handler         = "handler.lambda_handler"
  runtime         = "python3.9"
  timeout         = 30

  environment {
    variables = {
      SNS_TOPIC_ARN = var.sns_topic_arn
    }
  }

  depends_on = [data.archive_file.notification_service_zip]
  tags       = var.common_tags
}

# Archive files for Lambda deployment packages
data "archive_file" "products_zip" {
  type        = "zip"
  output_path = "${path.module}/../../../src/lambdas/api/products/products.zip"
  source_dir  = "${path.module}/../../../src/lambdas/api/products/"
}

data "archive_file" "orders_zip" {
  type        = "zip"
  output_path = "${path.module}/../../../src/lambdas/api/orders/orders.zip"
  source_dir  = "${path.module}/../../../src/lambdas/api/orders/"
}

data "archive_file" "cart_zip" {
  type        = "zip"
  output_path = "${path.module}/../../../src/lambdas/api/cart/cart.zip"
  source_dir  = "${path.module}/../../../src/lambdas/api/cart/"
}

data "archive_file" "order_processor_zip" {
  type        = "zip"
  output_path = "${path.module}/../../../src/lambdas/events/order-processor/order-processor.zip"
  source_dir  = "${path.module}/../../../src/lambdas/events/order-processor/"
}

data "archive_file" "inventory_manager_zip" {
  type        = "zip"
  output_path = "${path.module}/../../../src/lambdas/events/inventory-manager/inventory-manager.zip"
  source_dir  = "${path.module}/../../../src/lambdas/events/inventory-manager/"
}

data "archive_file" "notification_service_zip" {
  type        = "zip"
  output_path = "${path.module}/../../../src/lambdas/events/notification-service/notification-service.zip"
  source_dir  = "${path.module}/../../../src/lambdas/events/notification-service/"
}