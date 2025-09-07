import json
import boto3
import os
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
eventbridge = boto3.client('events')

orders_table = dynamodb.Table(os.environ['ORDERS_TABLE'])
inventory_table = dynamodb.Table(os.environ['INVENTORY_TABLE'])
event_bus_name = os.environ['EVENT_BUS_NAME']

def lambda_handler(event, context):
    """
    Process order events from EventBridge
    """
    try:
        for record in event['Records']:
            detail = json.loads(record['body'])
            detail_type = detail['detail-type']
            order_data = detail['detail']
            
            if detail_type == 'Order Created':
                process_new_order(order_data)
            elif detail_type == 'Order Updated':
                process_order_update(order_data)
                
        return {'statusCode': 200}
        
    except Exception as e:
        print(f"Error processing order: {str(e)}")
        raise e

def process_new_order(order_data):
    """
    Process a new order - check inventory and update stock
    """
    order_id = order_data['orderId']
    items = order_data['items']
    
    # Check inventory for all items
    inventory_available = True
    for item in items:
        product_id = item['productId']
        quantity = item['quantity']
        
        # Get current inventory
        inventory_response = inventory_table.get_item(
            Key={'productId': product_id}
        )
        
        if 'Item' not in inventory_response:
            inventory_available = False
            break
            
        current_stock = inventory_response['Item']['stock']
        if current_stock < quantity:
            inventory_available = False
            break
    
    if inventory_available:
        # Reserve inventory
        for item in items:
            product_id = item['productId']
            quantity = item['quantity']
            
            inventory_table.update_item(
                Key={'productId': product_id},
                UpdateExpression='SET stock = stock - :quantity, reservedStock = reservedStock + :quantity, updatedAt = :updatedAt',
                ExpressionAttributeValues={
                    ':quantity': quantity,
                    ':updatedAt': datetime.utcnow().isoformat()
                }
            )
        
        # Update order status
        orders_table.update_item(
            Key={'orderId': order_id},
            UpdateExpression='SET #status = :status, updatedAt = :updatedAt',
            ExpressionAttributeNames={'#status': 'status'},
            ExpressionAttributeValues={
                ':status': 'confirmed',
                ':updatedAt': datetime.utcnow().isoformat()
            }
        )
        
        # Publish order confirmed event
        eventbridge.put_events(
            Entries=[
                {
                    'Source': 'ecommerce.orders',
                    'DetailType': 'Order Confirmed',
                    'Detail': json.dumps(order_data),
                    'EventBusName': event_bus_name
                }
            ]
        )
        
    else:
        # Cancel order due to insufficient inventory
        orders_table.update_item(
            Key={'orderId': order_id},
            UpdateExpression='SET #status = :status, updatedAt = :updatedAt',
            ExpressionAttributeNames={'#status': 'status'},
            ExpressionAttributeValues={
                ':status': 'cancelled',
                ':updatedAt': datetime.utcnow().isoformat()
            }
        )
        
        # Publish order cancelled event
        eventbridge.put_events(
            Entries=[
                {
                    'Source': 'ecommerce.orders',
                    'DetailType': 'Order Cancelled',
                    'Detail': json.dumps({**order_data, 'reason': 'Insufficient inventory'}),
                    'EventBusName': event_bus_name
                }
            ]
        )

def process_order_update(order_data):
    """
    Process order updates
    """
    print(f"Processing order update: {order_data['orderId']}")
    # Add custom logic for order updates