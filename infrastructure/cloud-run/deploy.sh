#!/bin/bash

# LegalMind Cloud Run Deployment Script
# This script deploys all microservices to Google Cloud Run

set -e

# Configuration
PROJECT_ID=${GCP_PROJECT_ID:-"your-project-id"}
REGION=${GCP_REGION:-"us-central1"}
REGISTRY="gcr.io"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Services to deploy
SERVICES=(
  "api-gateway"
  "parser-service"
  "role-assignment"
  "agent-orchestrator"
  "video-generator"
  "report-generator"
)

echo -e "${GREEN}Starting LegalMind deployment to Cloud Run${NC}"
echo "Project ID: $PROJECT_ID"
echo "Region: $REGION"
echo ""

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}Error: gcloud CLI is not installed${NC}"
    exit 1
fi

# Set project
echo -e "${YELLOW}Setting GCP project...${NC}"
gcloud config set project $PROJECT_ID

# Enable required APIs
echo -e "${YELLOW}Enabling required APIs...${NC}"
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  containerregistry.googleapis.com \
  firestore.googleapis.com \
  bigquery.googleapis.com \
  pubsub.googleapis.com \
  secretmanager.googleapis.com

# Create service account if it doesn't exist
echo -e "${YELLOW}Creating service account...${NC}"
if ! gcloud iam service-accounts describe legalmind-service-account@${PROJECT_ID}.iam.gserviceaccount.com &> /dev/null; then
  gcloud iam service-accounts create legalmind-service-account \
    --display-name="LegalMind Service Account"
fi

# Grant necessary permissions
echo -e "${YELLOW}Granting permissions to service account...${NC}"
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:legalmind-service-account@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/datastore.user"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:legalmind-service-account@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/bigquery.dataViewer"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:legalmind-service-account@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/storage.objectAdmin"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:legalmind-service-account@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/pubsub.publisher"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:legalmind-service-account@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/pubsub.subscriber"

# Create Cloud Storage buckets
echo -e "${YELLOW}Creating Cloud Storage buckets...${NC}"
gsutil mb -p $PROJECT_ID -l $REGION gs://legalmind-documents-${PROJECT_ID} 2>/dev/null || true
gsutil mb -p $PROJECT_ID -l $REGION gs://legalmind-videos-${PROJECT_ID} 2>/dev/null || true
gsutil mb -p $PROJECT_ID -l $REGION gs://legalmind-reports-${PROJECT_ID} 2>/dev/null || true

# Create Pub/Sub topics
echo -e "${YELLOW}Creating Pub/Sub topics...${NC}"
gcloud pubsub topics create parser-complete 2>/dev/null || true
gcloud pubsub topics create roles-assigned 2>/dev/null || true
gcloud pubsub topics create verdict-announced 2>/dev/null || true

# Deploy each service
for SERVICE in "${SERVICES[@]}"; do
  echo -e "${GREEN}Deploying $SERVICE...${NC}"
  
  # Build and push Docker image
  echo "Building Docker image for $SERVICE..."
  cd ../../backend/$SERVICE
  
  gcloud builds submit \
    --tag ${REGISTRY}/${PROJECT_ID}/${SERVICE}:latest \
    --timeout=20m
  
  # Deploy to Cloud Run
  echo "Deploying $SERVICE to Cloud Run..."
  
  # Set timeout based on service
  TIMEOUT=300
  if [ "$SERVICE" == "video-generator" ]; then
    TIMEOUT=600
  fi
  
  gcloud run deploy $SERVICE \
    --image ${REGISTRY}/${PROJECT_ID}/${SERVICE}:latest \
    --platform managed \
    --region $REGION \
    --service-account legalmind-service-account@${PROJECT_ID}.iam.gserviceaccount.com \
    --allow-unauthenticated \
    --min-instances 0 \
    --max-instances 10 \
    --cpu 2 \
    --memory 4Gi \
    --timeout ${TIMEOUT}s \
    --set-env-vars "GCP_PROJECT_ID=${PROJECT_ID},GCP_REGION=${REGION},FIRESTORE_PROJECT_ID=${PROJECT_ID},BIGQUERY_DATASET=legal_db"
  
  echo -e "${GREEN}✓ $SERVICE deployed successfully${NC}"
  echo ""
done

# Get service URLs
echo -e "${GREEN}Deployment complete!${NC}"
echo ""
echo "Service URLs:"
for SERVICE in "${SERVICES[@]}"; do
  URL=$(gcloud run services describe $SERVICE --region $REGION --format 'value(status.url)')
  echo "  $SERVICE: $URL"
done

echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "1. Update frontend environment variables with API Gateway URL"
echo "2. Deploy Firestore rules: firebase deploy --only firestore:rules,firestore:indexes"
echo "3. Populate BigQuery with legal data: bq load --source_format=CSV ..."
echo "4. Create secrets in Secret Manager for API keys"
echo ""
echo -e "${GREEN}Deployment script completed!${NC}"
