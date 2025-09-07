import json
import boto3
import os
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
eventbridge = boto3.client('events')

inventory_table = dynamodb.Table(os.environ['INVENTORY_TABLE'])
event_bus_name = os.environ['EVENT_BUS_NAME']

def lambda_handler(event, context):
    """
    Manage inventory events and stock levels
    """
    try:
        for record in event['Records']:
            detail = json.loads(record['body'])
            detail_type = detail['detail-type']
            inventory_data = detail['detail']
            
            if detail_type == 'Stock Updated':
                check_low_stock(inventory_data)
            elif detail_type == 'Low Stock Alert':
                handle_low_stock_alert(inventory_data)
                
        return {'statusCode': 200}
        
    except Exception as e:
        print(f"Error managing inventory: {str(e)}")
        raise e

def check_low_stock(inventory_data):
    """
    Check if stock levels are low and send alerts
    """
    product_id = inventory_data['productId']
    current_stock = inventory_data['stock']
    low_stock_threshold = inventory_data.get('lowStockThreshold', 10)
    
    if current_stock <= low_stock_threshold:
        # Publish low stock alert
        eventbridge.put_events(
            Entries=[
                {
                    'Source': 'ecommerce.inventory',
                    'DetailType': 'Low Stock Alert',
                    'Detail': json.dumps({
                        'productId': product_id,
                        'currentStock': current_stock,
                        'threshold': low_stock_threshold,
                        'timestamp': datetime.utcnow().isoformat()
                    }),
                    'EventBusName': event_bus_name
                }
            ]
        )

def handle_low_stock_alert(alert_data):
    """
    Handle low stock alerts - could trigger reordering
    """
    product_id = alert_data['productId']
    current_stock = alert_data['currentStock']
    
    print(f"Low stock alert for product {product_id}: {current_stock} units remaining")
    
    # Here you could implement automatic reordering logic
    # For now, just log the alert
    
def update_inventory(product_id, quantity_change, operation='add'):
    """
    Update inventory levels
    """
    try:
        if operation == 'add':
            inventory_table.update_item(
                Key={'productId': product_id},
                UpdateExpression='SET stock = stock + :quantity, updatedAt = :updatedAt',
                ExpressionAttributeValues={
                    ':quantity': quantity_change,
                    ':updatedAt': datetime.utcnow().isoformat()
                }
            )
        elif operation == 'subtract':
            inventory_table.update_item(
                Key={'productId': product_id},
                UpdateExpression='SET stock = stock - :quantity, updatedAt = :updatedAt',
                ExpressionAttributeValues={
                    ':quantity': quantity_change,
                    ':updatedAt': datetime.utcnow().isoformat()
                },
                ConditionExpression='stock >= :quantity'
            )
        
        # Get updated inventory
        response = inventory_table.get_item(Key={'productId': product_id})
        if 'Item' in response:
            updated_inventory = response['Item']
            
            # Publish stock updated event
            eventbridge.put_events(
                Entries=[
                    {
                        'Source': 'ecommerce.inventory',
                        'DetailType': 'Stock Updated',
                        'Detail': json.dumps(updated_inventory, default=str),
                        'EventBusName': event_bus_name
                    }
                ]
            )
            
    except Exception as e:
        print(f"Error updating inventory: {str(e)}")
        raise e