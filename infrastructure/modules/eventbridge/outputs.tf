output "event_bus" {
  description = "EventBridge custom bus"
  value       = aws_cloudwatch_event_bus.ecommerce
}

output "event_bus_name" {
  description = "EventBridge custom bus name"
  value       = aws_cloudwatch_event_bus.ecommerce.name
}

output "event_rules" {
  description = "EventBridge rules"
  value = {
    order_events     = aws_cloudwatch_event_rule.order_events
    inventory_events = aws_cloudwatch_event_rule.inventory_events
    payment_events   = aws_cloudwatch_event_rule.payment_events
  }
}