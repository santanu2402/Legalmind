#!/bin/bash
# Complete Deployment Script for LegalMind
# Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6

set -e

echo "========================================="
echo "LegalMind Complete Deployment Script"
echo "========================================="

# Load environment variables from .env file if it exists
if [ -f .env ]; then
    echo "Loading environment variables from .env..."
    export $(cat .env | grep -v '^#' | xargs)
    echo "✅ Environment variables loaded"
else
    echo "⚠️  No .env file found. Using system environment variables."
fi

# Check required environment variables
required_vars=("GCP_PROJECT_ID" "GEMINI_API_KEY" "GCS_BUCKET_NAME")
for var in "${required_vars[@]}"; do
    if [ -z "${!var}" ]; then
        echo "❌ Error: $var is not set"
        echo "Please create a .env file or set environment variables"
        exit 1
    fi
done

PROJECT_ID=$GCP_PROJECT_ID
REGION=${GCP_REGION:-"us-central1"}

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "Activating Python virtual environment..."
    source venv/bin/activate
else
    echo "⚠️  No virtual environment found. Run ./setup_python_env.sh first"
    echo "Continuing with system Python..."
fi

echo "Project ID: $PROJECT_ID"
echo "Region: $REGION"
echo ""

# Step 1: Enable required APIs
echo "Step 1: Enabling required Google Cloud APIs..."
gcloud services enable \
    run.googleapis.com \
    firestore.googleapis.com \
    storage.googleapis.com \
    bigquery.googleapis.com \
    pubsub.googleapis.com \
    cloudbuild.googleapis.com \
    logging.googleapis.com \
    --project=$PROJECT_ID

echo "✓ APIs enabled"
echo ""

# Step 2: Create Cloud Storage buckets
echo "Step 2: Creating Cloud Storage buckets..."
gsutil mb -p $PROJECT_ID -l $REGION gs://${GCS_BUCKET_NAME}-documents || echo "Documents bucket already exists"
gsutil mb -p $PROJECT_ID -l $REGION gs://${GCS_BUCKET_NAME}-videos || echo "Videos bucket already exists"
gsutil mb -p $PROJECT_ID -l $REGION gs://${GCS_BUCKET_NAME}-reports || echo "Reports bucket already exists"

echo "✓ Storage buckets created"
echo ""

# Step 3: Initialize Firestore
echo "Step 3: Initializing Firestore..."
if gcloud firestore databases describe --project=$PROJECT_ID 2>/dev/null; then
    echo "✓ Firestore already exists, skipping creation"
else
    gcloud firestore databases create --location=$REGION --project=$PROJECT_ID
    echo "✓ Firestore initialized"
fi
echo ""

# Step 4: Create BigQuery dataset and populate data
echo "Step 4: Setting up BigQuery legal database..."
bq mk --dataset --location=US ${PROJECT_ID}:legal_db || echo "Dataset already exists"

# Run population script
echo "Populating legal knowledge base..."
python3 infrastructure/bigquery/populate_data.py

echo "✓ BigQuery setup complete"
echo ""

# Step 5: Create Pub/Sub topics and subscriptions
echo "Step 5: Creating Pub/Sub topics and subscriptions..."

# Topics
gcloud pubsub topics create parsing-complete --project=$PROJECT_ID || echo "Topic exists"
gcloud pubsub topics create roles-assigned --project=$PROJECT_ID || echo "Topic exists"
gcloud pubsub topics create verdict-announced --project=$PROJECT_ID || echo "Topic exists"

# Subscriptions
gcloud pubsub subscriptions create parsing-complete-sub \
    --topic=parsing-complete \
    --project=$PROJECT_ID || echo "Subscription exists"

gcloud pubsub subscriptions create roles-assigned-sub \
    --topic=roles-assigned \
    --project=$PROJECT_ID || echo "Subscription exists"

gcloud pubsub subscriptions create verdict-announced-sub \
    --topic=verdict-announced \
    --project=$PROJECT_ID || echo "Subscription exists"

gcloud pubsub subscriptions create verdict-announced-sub-report \
    --topic=verdict-announced \
    --project=$PROJECT_ID || echo "Subscription exists"

echo "✓ Pub/Sub setup complete"
echo ""

# Step 6: Build and deploy microservices
echo "Step 6: Building and deploying microservices..."

services=("parser-service" "role-assignment" "agent-orchestrator" "video-generator" "report-generator" "api-gateway")

for service in "${services[@]}"; do
    echo "Deploying $service..."
    
    cd backend/$service
    
    # Build container
    gcloud builds submit --tag gcr.io/$PROJECT_ID/$service --project=$PROJECT_ID
    
    # Deploy to Cloud Run
    gcloud run deploy $service \
        --image gcr.io/$PROJECT_ID/$service \
        --platform managed \
        --region $REGION \
        --allow-unauthenticated \
        --set-env-vars "GCP_PROJECT_ID=$PROJECT_ID,FIRESTORE_PROJECT_ID=$PROJECT_ID,GEMINI_API_KEY=$GEMINI_API_KEY,GCS_BUCKET_NAME=$GCS_BUCKET_NAME,BIGQUERY_DATASET=legal_db,GCP_REGION=$REGION" \
        --memory 4Gi \
        --cpu 2 \
        --timeout 600 \
        --max-instances 10 \
        --min-instances 0 \
        --project=$PROJECT_ID
    
    echo "✓ $service deployed"
    cd ../..
done

echo ""
echo "✓ All microservices deployed"
echo ""

# Step 7: Get service URLs
echo "Step 7: Retrieving service URLs..."
API_GATEWAY_URL=$(gcloud run services describe api-gateway --platform managed --region $REGION --format 'value(status.url)' --project=$PROJECT_ID)

echo "API Gateway URL: $API_GATEWAY_URL"
echo ""

# Step 8: Deploy frontend
echo "Step 8: Deploying frontend..."
cd frontend

# Update environment variables
cat > .env.production << EOF
NEXT_PUBLIC_API_URL=$API_GATEWAY_URL
EOF

# Build and deploy (assuming Vercel or similar)
echo "Frontend environment configured"
echo "Run 'npm run build' and deploy to your hosting platform"
echo ""

cd ..

# Step 9: Run health checks
echo "Step 9: Running health checks..."
for service in "${services[@]}"; do
    SERVICE_URL=$(gcloud run services describe $service --platform managed --region $REGION --format 'value(status.url)' --project=$PROJECT_ID)
    echo "Checking $service at $SERVICE_URL/health..."
    
    response=$(curl -s -o /dev/null -w "%{http_code}" $SERVICE_URL/health || echo "000")
    if [ "$response" = "200" ]; then
        echo "✓ $service is healthy"
    else
        echo "⚠ $service health check returned $response"
    fi
done

echo ""
echo "========================================="
echo "✅ Deployment Complete!"
echo "========================================="
echo ""
echo "API Gateway URL: $API_GATEWAY_URL"
echo ""
echo "Next steps:"
echo "1. Update frontend/.env.production with API Gateway URL"
echo "2. Deploy frontend to hosting platform"
echo "3. Run integration tests: python backend/tests/test_end_to_end.py"
echo "4. Monitor logs: gcloud logging read --project=$PROJECT_ID"
echo ""
