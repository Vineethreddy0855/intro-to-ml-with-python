#!/bin/bash

# Deploy to AWS Lambda
# Usage: ./deploy_aws.sh [FUNCTION_NAME] [REGION]

FUNCTION_NAME=${1:-"xlsb-to-xlsx-converter"}
REGION=${2:-"us-east-1"}
ROLE_ARN=${3:-"arn:aws:iam::YOUR_ACCOUNT_ID:role/lambda-execution-role"}

echo "Preparing AWS Lambda deployment..."
echo "Function: $FUNCTION_NAME"
echo "Region: $REGION"

# Create deployment package
echo "Creating deployment package..."
pip install -r requirements.txt -t package/
cp main.py package/
cd package
zip -r ../lambda_function.zip .
cd ..

# Create or update Lambda function
echo "Deploying to AWS Lambda..."
aws lambda create-function \
  --function-name $FUNCTION_NAME \
  --runtime python3.11 \
  --role $ROLE_ARN \
  --handler main.lambda_handler \
  --zip-file fileb://lambda_function.zip \
  --timeout 300 \
  --memory-size 512 \
  --region $REGION \
  2>/dev/null || \
aws lambda update-function-code \
  --function-name $FUNCTION_NAME \
  --zip-file fileb://lambda_function.zip \
  --region $REGION

# Create API Gateway trigger (optional)
echo "To add HTTP trigger, create an API Gateway and connect it to this Lambda function"
echo "Deployment complete!"

# Cleanup
rm -rf package lambda_function.zip
