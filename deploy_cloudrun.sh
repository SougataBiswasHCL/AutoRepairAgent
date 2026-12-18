#!/usr/bin/env bash
set -euo pipefail
: "${GOOGLE_CLOUD_PROJECT:?Set project}" "${GEMINI_MODEL:?Set approved model}" "${SERVICE_ACCOUNT:?Set runtime service account email}"
REGION=${RUN_REGION:-us-central1}
gcloud run deploy galileo-poc --source . --project "$GOOGLE_CLOUD_PROJECT" --region "$REGION" --service-account "$SERVICE_ACCOUNT" --no-allow-unauthenticated --port 8080 --max-instances 1 --concurrency 1 --set-env-vars "GOOGLE_CLOUD_PROJECT=$GOOGLE_CLOUD_PROJECT,GOOGLE_CLOUD_LOCATION=${GOOGLE_CLOUD_LOCATION:-us-central1},GEMINI_MODEL=$GEMINI_MODEL,APP_MODE=vertex"
