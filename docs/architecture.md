# 🏗️ System Architecture

## Overview

The Serverless E-commerce Platform is built using AWS serverless services with an event-driven architecture pattern. This design ensures high scalability, cost-effectiveness, and maintainability.

## Architecture Diagram

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   CloudFront    │    │   API Gateway    │    │   EventBridge   │
│   (Frontend)    │◄──►│   (REST API)     │◄──►│  (Event Bus)    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                        │                        │
         ▼                        ▼                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│       S3        │    │     Lambda       │    │     Lambda      │
│  (Static Site)  │    │  (API Handlers)  │    │ (Event Handlers)│
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
                       ┌──────────────────┐    ┌─────────────────┐
                       │    DynamoDB      │    │      SNS        │
                       │   (Database)     │    │ (Notifications) │
                       └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │     Cognito      │
                       │ (Authentication) │
                       └──────────────────┘
```

## Core Components

### 1. Frontend Layer
- **S3**: Static website hosting for React/Vue/Angular applications
- **CloudFront**: Global CDN for fast content delivery and caching
- **Route 53**: DNS management (optional, for custom domains)

### 2. API Layer
- **API Gateway**: RESTful API endpoints with built-in throttling and caching
- **Lambda Functions**: Serverless compute for API request handling
- **Cognito Authorizer**: JWT token validation for protected endpoints

### 3. Data Layer
- **DynamoDB**: NoSQL database with auto-scaling capabilities
- **DynamoDB Streams**: Real-time data change capture for event triggers

### 4. Event-Driven Layer
- **EventBridge**: Custom event bus for decoupled service communication
- **Lambda Functions**: Event processors for business logic
- **SNS**: Push notifications for order updates and alerts

### 5. Security Layer
- **Cognito User Pools**: User authentication and management
- **Cognito Identity Pools**: Temporary AWS credentials for authenticated users
- **IAM Roles**: Fine-grained access control for all services

## Data Flow

### 1. User Registration & Authentication
```
User → CloudFront → Cognito → JWT Token → API Gateway
```

### 2. Product Browsing
```
User → CloudFront → API Gateway → Products Lambda → DynamoDB
```

### 3. Order Processing (Event-Driven)
```
Order Created → EventBridge → Order Processor → Inventory Check
                           → Notification Service → SNS → Email/SMS
                           → Inventory Manager → Stock Updates
```

## Database Design

### Tables Structure

#### Products Table
- **Primary Key**: `productId`
- **GSI**: `category` (for category-based queries)
- **Attributes**: name, description, price, imageUrl, timestamps

#### Orders Table
- **Primary Key**: `orderId`
- **GSI1**: `userId` + `orderId` (user's orders)
- **GSI2**: `status` (orders by status)
- **Attributes**: items, total, shippingAddress, paymentMethod, timestamps

#### Cart Table
- **Primary Key**: `userId` (partition) + `productId` (sort)
- **Attributes**: name, price, quantity, imageUrl, timestamps

#### Inventory Table
- **Primary Key**: `productId`
- **Attributes**: stock, reservedStock, lowStockThreshold, timestamps

## Event Schema

### Order Events
```json
{
  "source": "ecommerce.orders",
  "detail-type": "Order Created | Order Confirmed | Order Cancelled",
  "detail": {
    "orderId": "string",
    "userId": "string",
    "items": "array",
    "total": "number",
    "status": "string"
  }
}
```

### Inventory Events
```json
{
  "source": "ecommerce.inventory", 
  "detail-type": "Stock Updated | Low Stock Alert",
  "detail": {
    "productId": "string",
    "currentStock": "number",
    "threshold": "number"
  }
}
```

## Scalability Considerations

### Auto-Scaling Components
- **Lambda**: Automatic scaling based on request volume
- **DynamoDB**: On-demand billing with auto-scaling
- **API Gateway**: Built-in throttling and caching
- **CloudFront**: Global edge locations for content delivery

### Performance Optimizations
- **DynamoDB**: Single-table design with GSIs for query patterns
- **Lambda**: Connection pooling and warm-up strategies
- **API Gateway**: Response caching for frequently accessed data
- **CloudFront**: Static asset caching and compression

## Security Best Practices

### Authentication & Authorization
- JWT tokens with short expiration times
- Refresh token rotation
- API Gateway authorizers for protected endpoints
- Cognito user pool policies

### Data Protection
- DynamoDB encryption at rest
- HTTPS/TLS for all communications
- CORS configuration for cross-origin requests
- IAM least privilege access

### Monitoring & Logging
- CloudWatch Logs for all Lambda functions
- CloudWatch Metrics for performance monitoring
- AWS X-Ray for distributed tracing
- EventBridge event tracking

## Cost Optimization

### Pay-per-Use Services
- Lambda: Pay only for execution time
- DynamoDB: On-demand billing for actual usage
- API Gateway: Pay per API call
- S3: Storage and transfer costs only

### Free Tier Benefits
- Lambda: 1M free requests per month
- DynamoDB: 25GB free storage
- CloudFront: 50GB free data transfer
- API Gateway: 1M free API calls

## Disaster Recovery

### Multi-AZ Deployment
- DynamoDB: Automatic multi-AZ replication
- Lambda: Runs across multiple AZs
- S3: 99.999999999% durability
- CloudFront: Global edge network

### Backup Strategy
- DynamoDB: Point-in-time recovery enabled
- S3: Versioning for static assets
- Lambda: Code stored in S3 automatically
- Infrastructure: Terraform state management