# Galileo V3 — synthetic sandbox
Windows: extract ZIP, open CMD in Galileo_V3, run `python app.py`, open http://127.0.0.1:8501. No pip dependencies. Click Load synthetic demo then AI Auto Repair Payment. Candidate is generated before review. Download XML, inspect evidence, approve/reject or edit input and rerun. Review is local only.

Regenerate data: `python generate.py`. Evaluate: `python evaluate.py`.

Architecture: browser → Python orchestrator → lexical cosine retrieval of historical case signatures (message-type filter) → exact SQLite lookup → allowlisted XML patch → protected-field validation → review dialog. Vertex mode additionally calls Gemini for a structured repair plan and evidence-grounded chat; set GOOGLE_CLOUD_PROJECT, GOOGLE_CLOUD_LOCATION, GEMINI_MODEL and GOOGLE_ACCESS_TOKEN in CMD using `set NAME=value`. Use an approved regional model and short-lived token. Vertex mode requires authorized network access and is not tested here. Never upload actual bank data. Offline mode is deterministic, not LLM or embedding-based semantic RAG. Similarity is lexical cosine, not probability of correctness. SOP and other knowledge JSON are starter reference documents, not all indexed by retrieval.

Data: 1,000 historical pairs and 100 separate evaluation pairs, 1,500 account rows referencing 500 fictional customers and 100 fictional bank codes. Nine synthetic failure categories. Internal XML is simplified; real source identifiers, original messages, actual schemas and business rules are not available. No real payment status or release changes. BKP and other repair rules are illustrative only. Review log records unverified decisions; no automatic promotion into knowledge base. Production learning requires independently confirmed reprocessing, pattern review and versioned approval. Edit regenerates from modified input, not arbitrary candidate patches. No authentication or production integration; localhost only.

Client data request: anonymized matched before/after files with original message and reprocessing outcome; error/status dictionaries; existing patterns and exceptions; internal XSD and ISO mapping; payment method/routing rules; account/party/BIC reference schemas and synthetic rows; SOPs; rejected cases; API contracts and authorization requirements. Obtain permission before using internal data in cloud.

## Cloud configuration (V3.1)
`config.yaml` uses JSON-compatible YAML to preserve zero-dependency offline mode. `config.py` loads it and applies environment overrides. Never store credentials in configuration. Cloud Shell:

```bash
python -m pip install -r requirements.txt
export GOOGLE_CLOUD_PROJECT="$(gcloud config get-value project)"
export GOOGLE_CLOUD_LOCATION=us-central1
export GEMINI_MODEL=YOUR_APPROVED_MODEL_ID
export APP_MODE=vertex HOST=0.0.0.0 PORT=8080
gcloud auth application-default login
python app.py
```
Use Cloud Shell Web Preview on port 8080. Enable Vertex AI API and obtain authorized Vertex AI User access first. For Cloud Run, enable Cloud Run, Cloud Build and Artifact Registry APIs and obtain deployment/build permissions. Set SERVICE_ACCOUNT to an existing dedicated runtime service account with roles/aiplatform.user, then run `bash deploy_cloudrun.sh`. The script requests authenticated access only; verify effective IAM policy and grant intended reviewers roles/run.invoker. Access using `gcloud run services proxy galileo-poc --region us-central1 --port 8080` and Web Preview. Adjust region as needed. Cloud deployment is untested. In-memory sessions and local review logs are ephemeral; even one instance may restart. This is synthetic-only, single-instance demonstration infrastructure, not production-ready. Durable database, identity-aware application authorization and audit storage are required before enterprise integration.

## V3.2 changes
Automatic repair on file selection or synthetic demo loading; manual rerun remains available. Request size and decision validation, unknown endpoint rejection, UTF-16/NUL XML rejection and non-root container runtime added. Cloud Shell helper: after ADC setup and setting GEMINI_MODEL, run `bash run_cloudshell.sh`. Use synthetic inputs only. See ARCHITECTURE.md for design and limitations. Cloud Run deployment is not verified. Local HTTP server is a demo, not a production web server.
