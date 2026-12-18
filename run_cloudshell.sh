#!/usr/bin/env bash
set -euo pipefail
export GOOGLE_CLOUD_PROJECT="${GOOGLE_CLOUD_PROJECT:-$(gcloud config get-value project)}"
: "${GEMINI_MODEL:?Set an approved Gemini model ID}"
export GOOGLE_CLOUD_LOCATION="${GOOGLE_CLOUD_LOCATION:-us-central1}"
export APP_MODE=vertex HOST=0.0.0.0 PORT=8080
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address=0.0.0.0 --server.port=8080 --server.headless=true
