#!/bin/bash
set -e

# ─────────────────────────────────────────────
# Configuration — update these values
# ─────────────────────────────────────────────
PROJECT_ID="your-gcp-project-id"
REGION="us-central1"
SERVICE_NAME="voice-agent-orchestrator"
IMAGE="gcr.io/$PROJECT_ID/$SERVICE_NAME"

# ─────────────────────────────────────────────
# Build & push Docker image
# ─────────────────────────────────────────────
echo "Building Docker image..."
docker build -t $IMAGE .

echo "Pushing image to GCR..."
docker push $IMAGE

# ─────────────────────────────────────────────
# Deploy to Cloud Run
# ─────────────────────────────────────────────
echo "Deploying to Cloud Run..."
gcloud run deploy $SERVICE_NAME \
  --image $IMAGE \
  --region $REGION \
  --platform managed \
  --allow-unauthenticated \
  --port 8000 \
  --set-env-vars PORT=8000 \
  --project $PROJECT_ID

echo ""
echo "Deployment complete!"
echo "Service URL:"
gcloud run services describe $SERVICE_NAME \
  --region $REGION \
  --project $PROJECT_ID \
  --format "value(status.url)"
