import json
import boto3
import os
import uuid
from decimal import Decimal
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
eventbridge = boto3.client('events')

orders_table = dynamodb.Table(os.environ['ORDERS_TABLE'])
cart_table = dynamodb.Table(os.environ['CART_TABLE'])
event_bus_name = os.environ['EVENT_BUS_NAME']

def lambda_handler(event, context):
    try:
        http_method = event['httpMethod']
        path = event['path']
        
        # Extract user ID from Cognito claims
        user_id = event['requestContext']['authorizer']['claims']['sub']
        
        if http_method == 'GET' and path == '/orders':
            return get_orders(user_id)
        elif http_method == 'POST' and path == '/orders':
            return create_order(event, user_id)
        else:
            return {
                'statusCode': 404,
                'headers': cors_headers(),
                'body': json.dumps({'message': 'Not found'})
            }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': cors_headers(),
            'body': json.dumps({'error': str(e)})
        }

def get_orders(user_id):
    response = orders_table.query(
        IndexName='UserOrdersIndex',
        KeyConditionExpression='userId = :userId',
        ExpressionAttributeValues={':userId': user_id},
        ScanIndexForward=False  # Latest orders first
    )
    
    return {
        'statusCode': 200,
        'headers': cors_headers(),
        'body': json.dumps(response['Items'], default=decimal_default)
    }

def create_order(event, user_id):
    body = json.loads(event['body'])
    
    # Get cart items
    cart_response = cart_table.query(
        KeyConditionExpression='userId = :userId',
        ExpressionAttributeValues={':userId': user_id}
    )
    
    if not cart_response['Items']:
        return {
            'statusCode': 400,
            'headers': cors_headers(),
            'body': json.dumps({'message': 'Cart is empty'})
        }
    
    # Calculate total
    total = sum(Decimal(str(item['price'])) * item['quantity'] for item in cart_response['Items'])
    
    order = {
        'orderId': str(uuid.uuid4()),
        'userId': user_id,
        'items': cart_response['Items'],
        'total': total,
        'status': 'pending',
        'shippingAddress': body['shippingAddress'],
        'paymentMethod': body['paymentMethod'],
        'createdAt': datetime.utcnow().isoformat(),
        'updatedAt': datetime.utcnow().isoformat()
    }
    
    # Save order
    orders_table.put_item(Item=order)
    
    # Clear cart
    for item in cart_response['Items']:
        cart_table.delete_item(
            Key={
                'userId': user_id,
                'productId': item['productId']
            }
        )
    
    # Publish order created event
    eventbridge.put_events(
        Entries=[
            {
                'Source': 'ecommerce.orders',
                'DetailType': 'Order Created',
                'Detail': json.dumps(order, default=decimal_default),
                'EventBusName': event_bus_name
            }
        ]
    )
    
    return {
        'statusCode': 201,
        'headers': cors_headers(),
        'body': json.dumps(order, default=decimal_default)
    }

def cors_headers():
    return {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
        'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS'
    }

def decimal_default(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError