# LegalMind Deployment Guide

This guide walks you through deploying LegalMind to Google Cloud Run.

## Prerequisites

1. **Google Cloud Project**
   - Create a new GCP project or use an existing one
   - Enable billing for the project
   - Install [Google Cloud SDK](https://cloud.google.com/sdk/docs/install)

2. **Required Tools**
   - Docker (for local testing)
   - Node.js 18+ (for frontend)
   - Python 3.11+ (for backend services)
   - Firebase CLI (for Firestore deployment)

3. **API Keys**
   - Google Gemini API key
   - Google Veo API key (if available)
   - Google Imagen API key (if available)

## Step 1: Initial Setup

### 1.1 Clone and Configure

```bash
# Clone the repository
git clone <repository-url>
cd legalmind

# Copy environment template
cp .env.example .env

# Edit .env with your configuration
nano .env
```

### 1.2 Set GCP Project

```bash
# Set your project ID
export GCP_PROJECT_ID="your-project-id"
export GCP_REGION="us-central1"

# Configure gcloud
gcloud config set project $GCP_PROJECT_ID
gcloud auth login
gcloud auth application-default login
```

## Step 2: Enable Google Cloud APIs

```bash
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  containerregistry.googleapis.com \
  firestore.googleapis.com \
  bigquery.googleapis.com \
  pubsub.googleapis.com \
  secretmanager.googleapis.com \
  aiplatform.googleapis.com
```

## Step 3: Create Service Account

```bash
# Create service account
gcloud iam service-accounts create legalmind-service-account \
  --display-name="LegalMind Service Account"

# Grant permissions
gcloud projects add-iam-policy-binding $GCP_PROJECT_ID \
  --member="serviceAccount:legalmind-service-account@${GCP_PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/datastore.user"

gcloud projects add-iam-policy-binding $GCP_PROJECT_ID \
  --member="serviceAccount:legalmind-service-account@${GCP_PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/bigquery.dataViewer"

gcloud projects add-iam-policy-binding $GCP_PROJECT_ID \
  --member="serviceAccount:legalmind-service-account@${GCP_PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/storage.objectAdmin"

gcloud projects add-iam-policy-binding $GCP_PROJECT_ID \
  --member="serviceAccount:legalmind-service-account@${GCP_PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/pubsub.editor"
```

## Step 4: Create Cloud Storage Buckets

```bash
# Create buckets for documents, videos, and reports
gsutil mb -p $GCP_PROJECT_ID -l $GCP_REGION gs://legalmind-documents-${GCP_PROJECT_ID}
gsutil mb -p $GCP_PROJECT_ID -l $GCP_REGION gs://legalmind-videos-${GCP_PROJECT_ID}
gsutil mb -p $GCP_PROJECT_ID -l $GCP_REGION gs://legalmind-reports-${GCP_PROJECT_ID}

# Enable encryption
gsutil encryption default -k projects/$GCP_PROJECT_ID/locations/$GCP_REGION/keyRings/legalmind/cryptoKeys/storage \
  gs://legalmind-documents-${GCP_PROJECT_ID}
```

## Step 5: Set Up Firestore

```bash
# Initialize Firestore in Native mode
gcloud firestore databases create --region=$GCP_REGION

# Deploy Firestore rules and indexes
cd infrastructure/firestore
firebase deploy --only firestore:rules,firestore:indexes
cd ../..
```

## Step 6: Set Up BigQuery

```bash
# Create dataset
bq mk --dataset --location=$GCP_REGION ${GCP_PROJECT_ID}:legal_db

# Create tables
bq query --use_legacy_sql=false < infrastructure/bigquery/schema.sql

# Load sample data
bq query --use_legacy_sql=false < infrastructure/bigquery/sample_data.sql
```

## Step 7: Create Pub/Sub Topics

```bash
# Create topics for inter-service communication
gcloud pubsub topics create parser-complete
gcloud pubsub topics create roles-assigned
gcloud pubsub topics create verdict-announced

# Create subscriptions
gcloud pubsub subscriptions create parser-complete-sub \
  --topic=parser-complete

gcloud pubsub subscriptions create roles-assigned-sub \
  --topic=roles-assigned

gcloud pubsub subscriptions create verdict-announced-sub \
  --topic=verdict-announced
```

## Step 8: Store API Keys in Secret Manager

```bash
# Create secrets for API keys
echo -n "your-gemini-api-key" | gcloud secrets create gemini-api-key \
  --data-file=- \
  --replication-policy="automatic"

echo -n "your-veo-api-key" | gcloud secrets create veo-api-key \
  --data-file=- \
  --replication-policy="automatic"

echo -n "your-imagen-api-key" | gcloud secrets create imagen-api-key \
  --data-file=- \
  --replication-policy="automatic"

# Grant service account access to secrets
gcloud secrets add-iam-policy-binding gemini-api-key \
  --member="serviceAccount:legalmind-service-account@${GCP_PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"

gcloud secrets add-iam-policy-binding veo-api-key \
  --member="serviceAccount:legalmind-service-account@${GCP_PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"

gcloud secrets add-iam-policy-binding imagen-api-key \
  --member="serviceAccount:legalmind-service-account@${GCP_PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

## Step 9: Deploy Backend Services

### Option A: Automated Deployment

```bash
cd infrastructure/cloud-run
chmod +x deploy.sh
./deploy.sh
```

### Option B: Manual Deployment

Deploy each service individually:

```bash
# Parser Service
cd backend/parser-service
gcloud builds submit --tag gcr.io/${GCP_PROJECT_ID}/parser-service
gcloud run deploy parser-service \
  --image gcr.io/${GCP_PROJECT_ID}/parser-service \
  --platform managed \
  --region $GCP_REGION \
  --allow-unauthenticated \
  --service-account legalmind-service-account@${GCP_PROJECT_ID}.iam.gserviceaccount.com

# Repeat for other services...
```

## Step 10: Deploy Frontend

```bash
cd frontend

# Install dependencies
npm install

# Build for production
npm run build

# Deploy to Cloud Run (or Vercel/Netlify)
gcloud run deploy legalmind-frontend \
  --source . \
  --platform managed \
  --region $GCP_REGION \
  --allow-unauthenticated
```

## Step 11: Configure Frontend Environment

Update frontend environment variables with deployed service URLs:

```bash
# Get API Gateway URL
API_GATEWAY_URL=$(gcloud run services describe api-gateway \
  --region $GCP_REGION \
  --format 'value(status.url)')

# Update frontend .env
echo "NEXT_PUBLIC_API_URL=$API_GATEWAY_URL" >> frontend/.env.production
```

## Step 12: Verify Deployment

```bash
# Check service health
curl https://api-gateway-<hash>-uc.a.run.app/health

# Test upload endpoint
curl -X POST https://api-gateway-<hash>-uc.a.run.app/api/upload \
  -F "file=@sample-case.pdf"
```

## Monitoring and Logging

### View Logs

```bash
# View logs for a specific service
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=parser-service" \
  --limit 50 \
  --format json

# Stream logs in real-time
gcloud logging tail "resource.type=cloud_run_revision"
```

### Set Up Monitoring Dashboard

1. Go to Cloud Console → Monitoring
2. Create a new dashboard
3. Add charts for:
   - Request count per service
   - Latency (p50, p95, p99)
   - Error rate
   - Container CPU/Memory usage

### Set Up Alerts

```bash
# Create alert for high error rate
gcloud alpha monitoring policies create \
  --notification-channels=<channel-id> \
  --display-name="High Error Rate" \
  --condition-display-name="Error rate > 5%" \
  --condition-threshold-value=0.05 \
  --condition-threshold-duration=300s
```

## Troubleshooting

### Common Issues

1. **Service fails to start**
   - Check logs: `gcloud logging read`
   - Verify environment variables
   - Check service account permissions

2. **Firestore permission denied**
   - Verify Firestore rules
   - Check service account has `datastore.user` role

3. **BigQuery access denied**
   - Verify service account has `bigquery.dataViewer` role
   - Check dataset exists and is in correct region

4. **Video generation timeout**
   - Increase Cloud Run timeout to 600s
   - Check Veo API quota

## Cost Optimization

1. **Set minimum instances to 0** for all services
2. **Use Cloud CDN** for video/PDF delivery
3. **Implement caching** for legal references
4. **Set up budget alerts** in Cloud Console
5. **Use committed use discounts** for predictable workloads

## Security Best Practices

1. **Enable VPC Service Controls**
2. **Use Cloud Armor** for DDoS protection
3. **Implement rate limiting** in API Gateway
4. **Regular security audits** with Cloud Security Command Center
5. **Rotate API keys** regularly
6. **Enable audit logging** for all services

## Updating Services

```bash
# Update a single service
cd backend/parser-service
gcloud builds submit --tag gcr.io/${GCP_PROJECT_ID}/parser-service:v2
gcloud run services update parser-service \
  --image gcr.io/${GCP_PROJECT_ID}/parser-service:v2 \
  --region $GCP_REGION
```

## Rollback

```bash
# List revisions
gcloud run revisions list --service=parser-service --region=$GCP_REGION

# Rollback to previous revision
gcloud run services update-traffic parser-service \
  --to-revisions=<previous-revision>=100 \
  --region=$GCP_REGION
```

## Clean Up

To delete all resources:

```bash
# Delete Cloud Run services
for service in api-gateway parser-service role-assignment agent-orchestrator video-generator report-generator; do
  gcloud run services delete $service --region=$GCP_REGION --quiet
done

# Delete Cloud Storage buckets
gsutil -m rm -r gs://legalmind-*

# Delete BigQuery dataset
bq rm -r -f legal_db

# Delete Pub/Sub topics
gcloud pubsub topics delete parser-complete roles-assigned verdict-announced

# Delete service account
gcloud iam service-accounts delete legalmind-service-account@${GCP_PROJECT_ID}.iam.gserviceaccount.com
```

## Support

For issues and questions:
- Check logs in Cloud Logging
- Review [API Documentation](./API.md)
- Open a GitHub issue
