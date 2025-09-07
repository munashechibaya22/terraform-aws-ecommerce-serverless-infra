output "tables" {
  description = "DynamoDB tables"
  value = {
    products  = aws_dynamodb_table.products
    orders    = aws_dynamodb_table.orders
    cart      = aws_dynamodb_table.cart
    inventory = aws_dynamodb_table.inventory
  }
}

output "table_names" {
  description = "DynamoDB table names"
  value = {
    products  = aws_dynamodb_table.products.name
    orders    = aws_dynamodb_table.orders.name
    cart      = aws_dynamodb_table.cart.name
    inventory = aws_dynamodb_table.inventory.name
  }
}