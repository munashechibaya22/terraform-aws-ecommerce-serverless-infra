# 🛒 Serverless E-commerce Platform

A complete event-driven serverless e-commerce platform built with AWS services and Terraform.

## 📁 Project Structure

```
terraform-aws-ecommerce-serverless/
├── 📂 infrastructure/           # Terraform Infrastructure as Code
│   ├── main.tf                 # Main configuration with modules
│   ├── variables.tf            # Input variables
│   ├── outputs.tf              # Output values
│   ├── 📂 modules/             # Reusable Terraform modules
│   │   ├── 📂 api-gateway/     # API Gateway configuration
│   │   ├── 📂 cognito/         # Authentication setup
│   │   ├── 📂 dynamodb/        # Database tables
│   │   ├── 📂 eventbridge/     # Event-driven architecture
│   │   ├── 📂 lambda/          # Lambda function configs
│   │   ├── 📂 s3-cloudfront/   # Frontend hosting
│   │   └── 📂 sns/             # Notifications
│   └── 📂 environments/        # Environment-specific configs
│       ├── dev.tfvars
│       ├── staging.tfvars
│       └── prod.tfvars
├── 📂 src/                     # Application source code
│   ├── 📂 lambdas/             # Lambda functions
│   │   ├── 📂 api/             # API endpoint handlers
│   │   │   ├── 📂 products/    # Products CRUD API
│   │   │   ├── 📂 orders/      # Orders management API
│   │   │   └── 📂 cart/        # Shopping cart API
│   │   └── 📂 events/          # Event-driven processors
│   │       ├── 📂 order-processor/     # Order validation
│   │       ├── 📂 inventory-manager/   # Stock management
│   │       └── 📂 notification-service/ # Notifications
│   └── 📂 shared/              # Shared utilities
│       └── utils.py            # Common functions
├── 📂 frontend/                # Frontend application (React/Vue/Angular)
│   ├── 📂 public/
│   ├── 📂 src/
│   └── package.json
├── 📂 docs/                    # Documentation
│   ├── architecture.md        # System architecture
│   ├── api.md                 # API documentation
│   └── deployment.md          # Deployment guide
├── 📂 scripts/                 # Automation scripts
│   ├── deploy.sh              # Deployment script
│   ├── test.sh                # Testing script
│   └── seed-data.py           # Sample data seeding
├── .gitignore
├── README.md
└── terraform.tfvars.example
```

## 🏗️ Architecture

### Core Services
- **Frontend**: S3 + CloudFront (Static hosting)
- **Authentication**: AWS Cognito (User pools + Identity pools)
- **API**: API Gateway + Lambda (REST APIs)
- **Database**: DynamoDB (NoSQL with streams)
- **Events**: EventBridge (Event-driven architecture)
- **Notifications**: SNS (Email/SMS notifications)

### Event-Driven Flow
```
Order Created → EventBridge → Order Processor → Inventory Check → Notification Service
                           → Inventory Manager → Stock Alerts
```

## 🚀 Quick Start

### Prerequisites
- AWS CLI configured
- Terraform >= 1.0
- Python 3.9+ (for Lambda functions)

### Deployment

1. **Clone and navigate**
   ```bash
   git clone <your-repo>
   cd terraform-aws-ecommerce-serverless
   ```

2. **Configure environment**
   ```bash
   cd infrastructure
   cp ../terraform.tfvars.example terraform.tfvars
   # Edit terraform.tfvars with your settings
   ```

3. **Deploy infrastructure**
   ```bash
   terraform init
   terraform plan
   terraform apply
   ```

4. **Get outputs**
   ```bash
   terraform output
   ```

## 📊 API Endpoints

### Products API
- `GET /products` - List all products
- `GET /products/{id}` - Get product details
- `POST /products` - Create product (Admin only)

### Orders API
- `GET /orders` - Get user orders (Auth required)
- `POST /orders` - Create order (Auth required)

### Cart API
- `GET /cart` - Get user cart (Auth required)
- `POST /cart` - Add to cart (Auth required)
- `PUT /cart` - Update cart item (Auth required)
- `DELETE /cart` - Remove from cart (Auth required)

## 🔐 Authentication

The platform uses AWS Cognito for authentication:

1. **User Registration**: Users sign up with email/password
2. **Email Verification**: Automatic email verification
3. **JWT Tokens**: Secure API access with JWT tokens
4. **Protected Routes**: Cart and Orders require authentication

## 📈 Event-Driven Architecture

### Events Published
- `ecommerce.products` → Product Created
- `ecommerce.orders` → Order Created, Order Confirmed, Order Cancelled
- `ecommerce.inventory` → Stock Updated, Low Stock Alert
- `ecommerce.payments` → Payment Processed, Payment Failed

### Event Handlers
- **Order Processor**: Validates orders, checks inventory
- **Inventory Manager**: Manages stock levels, sends alerts
- **Notification Service**: Sends email notifications

## 💾 Database Schema

### Products Table
```json
{
  "productId": "string",
  "name": "string",
  "description": "string",
  "price": "number",
  "category": "string",
  "imageUrl": "string",
  "createdAt": "timestamp",
  "updatedAt": "timestamp"
}
```

### Orders Table
```json
{
  "orderId": "string",
  "userId": "string",
  "items": "array",
  "total": "number",
  "status": "string",
  "shippingAddress": "object",
  "paymentMethod": "string",
  "createdAt": "timestamp",
  "updatedAt": "timestamp"
}
```

## 🔧 Configuration

### Environment Variables
Create `infrastructure/terraform.tfvars`:
```hcl
aws_region = "us-east-1"
environment = "dev"
domain_name = "your-domain.com"  # Optional
cors_allowed_origins = ["https://your-domain.com"]
```

## 📱 Frontend Integration

The infrastructure provides:
- **API Gateway URL**: For backend API calls
- **Cognito Configuration**: For user authentication
- **CloudFront Domain**: For hosting React/Vue/Angular apps

### Frontend Environment Variables
```javascript
const config = {
  apiUrl: 'https://your-api-id.execute-api.region.amazonaws.com/dev',
  cognitoUserPoolId: 'your-user-pool-id',
  cognitoClientId: 'your-client-id',
  cognitoIdentityPoolId: 'your-identity-pool-id',
  region: 'us-east-1'
};
```

## 💰 Cost Optimization

- **DynamoDB**: Pay-per-request billing
- **Lambda**: Pay-per-invocation with generous free tier
- **API Gateway**: Pay-per-request
- **S3**: Minimal storage costs for static assets
- **CloudFront**: Global CDN with free tier

## 🔒 Security Features

- **Authentication**: Cognito user pools with JWT tokens
- **Authorization**: API Gateway authorizers
- **CORS**: Configured for secure cross-origin requests
- **IAM**: Least privilege access for all services
- **Encryption**: DynamoDB encryption at rest

## 📈 Monitoring & Logging

- **CloudWatch Logs**: Automatic Lambda logging
- **CloudWatch Metrics**: API Gateway and Lambda metrics
- **DynamoDB Streams**: Real-time data changes
- **EventBridge**: Event tracking and debugging

## 🚀 Next Steps (Phase 2)

- [ ] Payment processing (Stripe integration)
- [ ] Product search (OpenSearch)
- [ ] Image upload (S3 presigned URLs)
- [ ] Admin dashboard
- [ ] Analytics (Kinesis + QuickSight)
- [ ] CI/CD pipeline (GitHub Actions)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.

---

**Built with ❤️ using AWS Serverless Services**