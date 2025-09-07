import json
import boto3
import os
from decimal import Decimal
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
eventbridge = boto3.client('events')

products_table = dynamodb.Table(os.environ['PRODUCTS_TABLE'])
event_bus_name = os.environ['EVENT_BUS_NAME']

def lambda_handler(event, context):
    try:
        http_method = event['httpMethod']
        path = event['path']
        
        if http_method == 'GET' and path == '/products':
            return get_products(event)
        elif http_method == 'GET' and '/products/' in path:
            return get_product(event)
        elif http_method == 'POST' and path == '/products':
            return create_product(event)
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

def get_products(event):
    query_params = event.get('queryStringParameters') or {}
    category = query_params.get('category')
    
    if category:
        response = products_table.query(
            IndexName='CategoryIndex',
            KeyConditionExpression='category = :category',
            ExpressionAttributeValues={':category': category}
        )
    else:
        response = products_table.scan()
    
    items = response['Items']
    
    return {
        'statusCode': 200,
        'headers': cors_headers(),
        'body': json.dumps(items, default=decimal_default)
    }

def get_product(event):
    product_id = event['pathParameters']['productId']
    
    response = products_table.get_item(Key={'productId': product_id})
    
    if 'Item' not in response:
        return {
            'statusCode': 404,
            'headers': cors_headers(),
            'body': json.dumps({'message': 'Product not found'})
        }
    
    return {
        'statusCode': 200,
        'headers': cors_headers(),
        'body': json.dumps(response['Item'], default=decimal_default)
    }

def create_product(event):
    body = json.loads(event['body'])
    
    product = {
        'productId': body['productId'],
        'name': body['name'],
        'description': body['description'],
        'price': Decimal(str(body['price'])),
        'category': body['category'],
        'imageUrl': body.get('imageUrl', ''),
        'createdAt': datetime.utcnow().isoformat(),
        'updatedAt': datetime.utcnow().isoformat()
    }
    
    products_table.put_item(Item=product)
    
    # Publish event
    eventbridge.put_events(
        Entries=[
            {
                'Source': 'ecommerce.products',
                'DetailType': 'Product Created',
                'Detail': json.dumps(product, default=decimal_default),
                'EventBusName': event_bus_name
            }
        ]
    )
    
    return {
        'statusCode': 201,
        'headers': cors_headers(),
        'body': json.dumps(product, default=decimal_default)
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