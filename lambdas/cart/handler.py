import json
import boto3
import os
from decimal import Decimal
from datetime import datetime

dynamodb = boto3.resource('dynamodb')

cart_table = dynamodb.Table(os.environ['CART_TABLE'])
products_table = dynamodb.Table(os.environ['PRODUCTS_TABLE'])

def lambda_handler(event, context):
    try:
        http_method = event['httpMethod']
        path = event['path']
        
        # Extract user ID from Cognito claims
        user_id = event['requestContext']['authorizer']['claims']['sub']
        
        if http_method == 'GET' and path == '/cart':
            return get_cart(user_id)
        elif http_method == 'POST' and path == '/cart':
            return add_to_cart(event, user_id)
        elif http_method == 'PUT' and path == '/cart':
            return update_cart_item(event, user_id)
        elif http_method == 'DELETE' and path == '/cart':
            return remove_from_cart(event, user_id)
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

def get_cart(user_id):
    response = cart_table.query(
        KeyConditionExpression='userId = :userId',
        ExpressionAttributeValues={':userId': user_id}
    )
    
    # Calculate total
    total = sum(Decimal(str(item['price'])) * item['quantity'] for item in response['Items'])
    
    return {
        'statusCode': 200,
        'headers': cors_headers(),
        'body': json.dumps({
            'items': response['Items'],
            'total': total
        }, default=decimal_default)
    }

def add_to_cart(event, user_id):
    body = json.loads(event['body'])
    product_id = body['productId']
    quantity = body['quantity']
    
    # Get product details
    product_response = products_table.get_item(Key={'productId': product_id})
    
    if 'Item' not in product_response:
        return {
            'statusCode': 404,
            'headers': cors_headers(),
            'body': json.dumps({'message': 'Product not found'})
        }
    
    product = product_response['Item']
    
    # Check if item already in cart
    cart_response = cart_table.get_item(
        Key={
            'userId': user_id,
            'productId': product_id
        }
    )
    
    if 'Item' in cart_response:
        # Update quantity
        new_quantity = cart_response['Item']['quantity'] + quantity
        cart_table.update_item(
            Key={
                'userId': user_id,
                'productId': product_id
            },
            UpdateExpression='SET quantity = :quantity, updatedAt = :updatedAt',
            ExpressionAttributeValues={
                ':quantity': new_quantity,
                ':updatedAt': datetime.utcnow().isoformat()
            }
        )
    else:
        # Add new item
        cart_item = {
            'userId': user_id,
            'productId': product_id,
            'name': product['name'],
            'price': product['price'],
            'quantity': quantity,
            'imageUrl': product.get('imageUrl', ''),
            'createdAt': datetime.utcnow().isoformat(),
            'updatedAt': datetime.utcnow().isoformat()
        }
        cart_table.put_item(Item=cart_item)
    
    return {
        'statusCode': 200,
        'headers': cors_headers(),
        'body': json.dumps({'message': 'Item added to cart'})
    }

def update_cart_item(event, user_id):
    body = json.loads(event['body'])
    product_id = body['productId']
    quantity = body['quantity']
    
    if quantity <= 0:
        return remove_from_cart(event, user_id)
    
    cart_table.update_item(
        Key={
            'userId': user_id,
            'productId': product_id
        },
        UpdateExpression='SET quantity = :quantity, updatedAt = :updatedAt',
        ExpressionAttributeValues={
            ':quantity': quantity,
            ':updatedAt': datetime.utcnow().isoformat()
        }
    )
    
    return {
        'statusCode': 200,
        'headers': cors_headers(),
        'body': json.dumps({'message': 'Cart updated'})
    }

def remove_from_cart(event, user_id):
    body = json.loads(event['body'])
    product_id = body['productId']
    
    cart_table.delete_item(
        Key={
            'userId': user_id,
            'productId': product_id
        }
    )
    
    return {
        'statusCode': 200,
        'headers': cors_headers(),
        'body': json.dumps({'message': 'Item removed from cart'})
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