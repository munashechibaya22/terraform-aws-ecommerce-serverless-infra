#!/usr/bin/env python3
"""
Seed sample data for the e-commerce platform
"""

import boto3
import json
from decimal import Decimal

def seed_products():
    """Seed sample products"""
    dynamodb = boto3.resource('dynamodb')
    
    # Get table name from Terraform output or environment
    table_name = "ecommerce-serverless-products"  # Update with actual table name
    table = dynamodb.Table(table_name)
    
    products = [
        {
            "productId": "prod-001",
            "name": "Wireless Headphones",
            "description": "High-quality wireless headphones with noise cancellation",
            "price": Decimal("99.99"),
            "category": "Electronics",
            "imageUrl": "https://example.com/headphones.jpg"
        },
        {
            "productId": "prod-002", 
            "name": "Smart Watch",
            "description": "Fitness tracking smartwatch with heart rate monitor",
            "price": Decimal("199.99"),
            "category": "Electronics",
            "imageUrl": "https://example.com/smartwatch.jpg"
        },
        {
            "productId": "prod-003",
            "name": "Coffee Mug",
            "description": "Ceramic coffee mug with ergonomic handle",
            "price": Decimal("12.99"),
            "category": "Home",
            "imageUrl": "https://example.com/mug.jpg"
        }
    ]
    
    for product in products:
        table.put_item(Item=product)
        print(f"✅ Added product: {product['name']}")

def seed_inventory():
    """Seed inventory data"""
    dynamodb = boto3.resource('dynamodb')
    
    table_name = "ecommerce-serverless-inventory"  # Update with actual table name
    table = dynamodb.Table(table_name)
    
    inventory_items = [
        {
            "productId": "prod-001",
            "stock": 50,
            "reservedStock": 0,
            "lowStockThreshold": 10
        },
        {
            "productId": "prod-002",
            "stock": 25,
            "reservedStock": 0,
            "lowStockThreshold": 5
        },
        {
            "productId": "prod-003",
            "stock": 100,
            "reservedStock": 0,
            "lowStockThreshold": 20
        }
    ]
    
    for item in inventory_items:
        table.put_item(Item=item)
        print(f"✅ Added inventory for product: {item['productId']}")

if __name__ == "__main__":
    print("🌱 Seeding sample data...")
    
    try:
        seed_products()
        seed_inventory()
        print("🎉 Sample data seeded successfully!")
    except Exception as e:
        print(f"❌ Error seeding data: {str(e)}")
        print("Make sure your AWS credentials are configured and the tables exist.")