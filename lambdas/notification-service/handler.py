import json
import boto3
import os
from datetime import datetime

sns = boto3.client('sns')
sns_topic_arn = os.environ['SNS_TOPIC_ARN']

def lambda_handler(event, context):
    """
    Send notifications based on order and inventory events
    """
    try:
        for record in event['Records']:
            detail = json.loads(record['body'])
            detail_type = detail['detail-type']
            event_data = detail['detail']
            
            if detail_type == 'Order Created':
                send_order_confirmation(event_data)
            elif detail_type == 'Order Confirmed':
                send_order_confirmed_notification(event_data)
            elif detail_type == 'Order Cancelled':
                send_order_cancelled_notification(event_data)
            elif detail_type == 'Low Stock Alert':
                send_low_stock_notification(event_data)
                
        return {'statusCode': 200}
        
    except Exception as e:
        print(f"Error sending notification: {str(e)}")
        raise e

def send_order_confirmation(order_data):
    """
    Send order confirmation notification
    """
    order_id = order_data['orderId']
    user_id = order_data['userId']
    total = order_data['total']
    
    message = f"""
    Order Confirmation
    
    Order ID: {order_id}
    Customer: {user_id}
    Total: ${total}
    Status: Pending
    
    Thank you for your order! We'll process it shortly.
    """
    
    sns.publish(
        TopicArn=sns_topic_arn,
        Subject=f'Order Confirmation - {order_id}',
        Message=message
    )

def send_order_confirmed_notification(order_data):
    """
    Send order confirmed notification
    """
    order_id = order_data['orderId']
    user_id = order_data['userId']
    
    message = f"""
    Order Confirmed
    
    Order ID: {order_id}
    Customer: {user_id}
    
    Your order has been confirmed and is being prepared for shipment.
    """
    
    sns.publish(
        TopicArn=sns_topic_arn,
        Subject=f'Order Confirmed - {order_id}',
        Message=message
    )

def send_order_cancelled_notification(order_data):
    """
    Send order cancelled notification
    """
    order_id = order_data['orderId']
    user_id = order_data['userId']
    reason = order_data.get('reason', 'Unknown reason')
    
    message = f"""
    Order Cancelled
    
    Order ID: {order_id}
    Customer: {user_id}
    Reason: {reason}
    
    We apologize for the inconvenience. Your payment will be refunded if applicable.
    """
    
    sns.publish(
        TopicArn=sns_topic_arn,
        Subject=f'Order Cancelled - {order_id}',
        Message=message
    )

def send_low_stock_notification(alert_data):
    """
    Send low stock alert to administrators
    """
    product_id = alert_data['productId']
    current_stock = alert_data['currentStock']
    threshold = alert_data['threshold']
    
    message = f"""
    Low Stock Alert
    
    Product ID: {product_id}
    Current Stock: {current_stock}
    Threshold: {threshold}
    
    Please reorder this product to avoid stockouts.
    """
    
    sns.publish(
        TopicArn=sns_topic_arn,
        Subject=f'Low Stock Alert - {product_id}',
        Message=message
    )