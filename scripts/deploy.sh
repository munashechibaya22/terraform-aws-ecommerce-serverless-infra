#!/bin/bash

# Serverless E-commerce Deployment Script

set -e

ENVIRONMENT=${1:-dev}
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "🚀 Deploying Serverless E-commerce Platform - Environment: $ENVIRONMENT"

# Change to infrastructure directory
cd "$PROJECT_ROOT/infrastructure"

# Check if environment file exists
if [ ! -f "environments/$ENVIRONMENT.tfvars" ]; then
    echo "❌ Environment file environments/$ENVIRONMENT.tfvars not found!"
    exit 1
fi

# Initialize Terraform
echo "📦 Initializing Terraform..."
terraform init

# Plan deployment
echo "📋 Planning deployment..."
terraform plan -var-file="environments/$ENVIRONMENT.tfvars"

# Ask for confirmation
read -p "🤔 Do you want to proceed with deployment? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ Deployment cancelled"
    exit 1
fi

# Apply changes
echo "🔨 Applying changes..."
terraform apply -var-file="environments/$ENVIRONMENT.tfvars" -auto-approve

# Display outputs
echo "✅ Deployment completed! Here are your outputs:"
terraform output

echo "🎉 Serverless E-commerce Platform deployed successfully!"
echo "📖 Check the README.md for next steps and API documentation."