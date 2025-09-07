# EventBridge Custom Bus
resource "aws_cloudwatch_event_bus" "ecommerce" {
  name = "${var.project_name}-events"
  tags = var.common_tags
}

# EventBridge Rules

# Order Events Rule
resource "aws_cloudwatch_event_rule" "order_events" {
  name           = "${var.project_name}-order-events"
  description    = "Capture order events"
  event_bus_name = aws_cloudwatch_event_bus.ecommerce.name

  event_pattern = jsonencode({
    source      = ["ecommerce.orders"]
    detail-type = ["Order Created", "Order Updated", "Order Cancelled"]
  })

  tags = var.common_tags
}

# Inventory Events Rule
resource "aws_cloudwatch_event_rule" "inventory_events" {
  name           = "${var.project_name}-inventory-events"
  description    = "Capture inventory events"
  event_bus_name = aws_cloudwatch_event_bus.ecommerce.name

  event_pattern = jsonencode({
    source      = ["ecommerce.inventory"]
    detail-type = ["Stock Updated", "Low Stock Alert"]
  })

  tags = var.common_tags
}

# Payment Events Rule
resource "aws_cloudwatch_event_rule" "payment_events" {
  name           = "${var.project_name}-payment-events"
  description    = "Capture payment events"
  event_bus_name = aws_cloudwatch_event_bus.ecommerce.name

  event_pattern = jsonencode({
    source      = ["ecommerce.payments"]
    detail-type = ["Payment Processed", "Payment Failed"]
  })

  tags = var.common_tags
}