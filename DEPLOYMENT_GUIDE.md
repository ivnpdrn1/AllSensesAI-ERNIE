# AllSensesAI Guardian - ERNIE Edition Deployment Guide

This guide covers both local demo deployment and production AWS deployment for the ERNIE-powered AllSensesAI Guardian system.

## 🏠 Local Demo Deployment

### Prerequisites
- Python 3.8+
- Baidu AI Studio account and API key
- Git (for cloning)

### Quick Setup
```bash
# 1. Setup the project
python setup.py

# 2. Configure ERNIE API key
# Edit ernie-allsenses/.env and add your AI_STUDIO_API_KEY

# 3. Run the demo
python run-demo.py

# 4. Access demo at http://localhost:5000
```

### Manual Setup
```bash
# Navigate to ERNIE directory
cd ernie-allsenses

# Install dependencies
pip install -r requirements.txt

# Create environment configuration
cp .env.example .env
# Edit .env and add your AI_STUDIO_API_KEY

# Run demo server
python src/demo_app.py
```

## ☁️ AWS Production Deployment

### Prerequisites
- AWS CLI configured with appropriate permissions
- Baidu AI Studio API key
- Domain name (optional, for HTTPS)

### Step 1: Deploy Core Infrastructure

```bash
# Deploy the core AWS infrastructure
aws cloudformation deploy \
  --template-file infrastructure/allsense-clean-core.yaml \
  --stack-name allsenses-ernie-prod \
  --capabilities CAPABILITY_IAM \
  --parameter-overrides \
    ProjectName=AllSensesERNIE \
    Environment=production
```

### Step 2: Deploy Lambda Function

```bash
# Package the ERNIE-powered Lambda function
zip -r allsenses-ernie-lambda.zip allsenseai-production-ready.py

# Deploy to AWS Lambda
aws lambda create-function \
  --function-name AllSensesERNIEHandler \
  --runtime python3.9 \
  --role arn:aws:iam::YOUR_ACCOUNT:role/AllSensesLambdaRole \
  --handler allsenseai-production-ready.lambda_handler \
  --zip-file fileb://allsenses-ernie-lambda.zip \
  --timeout 30 \
  --memory-size 512
```

### Step 3: Configure Environment Variables

```bash
# Set ERNIE API configuration
aws lambda update-function-configuration \
  --function-name AllSensesERNIEHandler \
  --environment Variables='{
    "AI_STUDIO_API_KEY":"your_baidu_ai_studio_token",
    "ERNIE_MODEL":"ernie-4.5-turbo-128k-preview",
    "AWS_REGION":"us-east-1",
    "SNS_TOPIC_ARN":"arn:aws:sns:us-east-1:YOUR_ACCOUNT:emergency-alerts"
  }'
```

### Step 4: Deploy Frontend (Optional)

```bash
# Deploy static frontend to S3 + CloudFront
aws cloudformation deploy \
  --template-file infrastructure/cloudfront-https-demo.yaml \
  --stack-name allsenses-ernie-frontend \
  --capabilities CAPABILITY_IAM

# Upload frontend files
aws s3 sync frontend/ s3://your-frontend-bucket/ --delete
```

### Step 5: Configure API Gateway

```bash
# Deploy API Gateway for Lambda integration
aws cloudformation deploy \
  --template-file infrastructure/api-gateway.yaml \
  --stack-name allsenses-ernie-api \
  --capabilities CAPABILITY_IAM \
  --parameter-overrides \
    LambdaFunctionName=AllSensesERNIEHandler
```

## 🔧 Configuration Options

### ERNIE Model Selection
Available models (configure via `ERNIE_MODEL` environment variable):
- `ernie-4.5-turbo-128k-preview` (recommended)
- `ernie-4.0-turbo-8k`
- `ernie-3.5-turbo`

### Threat Detection Thresholds
Configure in `threat_detector.py`:
```python
self.thresholds = {
    "high_threat_min_confidence": 0.6,    # Trigger emergency at 60%+
    "medium_threat_min_confidence": 0.4,  # Monitor mode at 40%+
    "emergency_words_min_confidence": 0.3 # Keyword override at 30%+
}
```

### AWS Resource Configuration
Key CloudFormation parameters:
- `ProjectName`: Prefix for all AWS resources
- `Environment`: dev/staging/production
- `RetentionDays`: CloudWatch log retention
- `AlertEmail`: SNS notification email

## 🧪 Testing Deployment

### Local Testing
```bash
# Test ERNIE integration
python -c "
from ernie_client import ERNIEThreatAnalyzer
client = ERNIEThreatAnalyzer()
print('ERNIE Model:', client.model)
print('Available Models:', client.available_models)
"

# Test demo scenarios
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "scenario_name": "Emergency Test",
    "audio_transcript": "Help! Someone is following me!",
    "motion_data": "Rapid movement, erratic patterns",
    "location_data": "Isolated parking lot"
  }'
```

### AWS Testing
```bash
# Test Lambda function directly
aws lambda invoke \
  --function-name AllSensesERNIEHandler \
  --payload file://test-payload.json \
  response.json

# Test via API Gateway
curl -X POST https://your-api-gateway-url/analyze \
  -H "Content-Type: application/json" \
  -d @test-payload.json
```

## 📊 Monitoring & Observability

### CloudWatch Metrics
- Lambda execution duration
- ERNIE API response times
- Error rates and types
- Emergency alert frequency

### Custom Dashboards
```bash
# Deploy monitoring dashboard
aws cloudformation deploy \
  --template-file infrastructure/monitoring.yaml \
  --stack-name allsenses-ernie-monitoring
```

### Alerting
Configure SNS topics for:
- Lambda function errors
- High emergency alert frequency
- ERNIE API failures
- System performance degradation

## 🔒 Security Considerations

### API Key Management
- Store ERNIE API key in AWS Secrets Manager
- Rotate keys regularly
- Use IAM roles for AWS service access

### Network Security
- Deploy Lambda in VPC for sensitive environments
- Use API Gateway with API keys/throttling
- Enable CloudTrail for audit logging

### Data Privacy
- Voice samples encrypted in transit and at rest
- Automatic deletion after emergency resolution
- GDPR/CCPA compliance features enabled

## 🚨 Troubleshooting

### Common Issues

**ERNIE API Connection Errors**
```bash
# Check API key configuration
aws lambda get-function-configuration \
  --function-name AllSensesERNIEHandler \
  --query 'Environment.Variables.AI_STUDIO_API_KEY'

# Test API connectivity
python -c "
import os
from ernie_client import ERNIEThreatAnalyzer
os.environ['AI_STUDIO_API_KEY'] = 'your_key'
client = ERNIEThreatAnalyzer()
print('Connection successful:', len(client.available_models) > 0)
"
```

**Lambda Timeout Issues**
```bash
# Increase timeout (max 15 minutes)
aws lambda update-function-configuration \
  --function-name AllSensesERNIEHandler \
  --timeout 60
```

**Memory Issues**
```bash
# Increase memory allocation
aws lambda update-function-configuration \
  --function-name AllSensesERNIEHandler \
  --memory-size 1024
```

## 📞 Support

For deployment issues:
1. Check CloudWatch logs for detailed error messages
2. Verify all environment variables are set correctly
3. Ensure IAM permissions are properly configured
4. Test ERNIE API connectivity independently

---

**Ready to deploy your ERNIE-powered emergency detection system!** 🚀