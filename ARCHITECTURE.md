# Galileo–Mereca V3.2 | Technical architecture

## Implemented flow
```mermaid
flowchart TD
 A[Simulated Galileo / Mereca browser] --> B[Python HTTP orchestrator]
 B --> C[XML parser and failure signature]
 C --> D[Historical lexical retrieval: top 3]
 C --> E[SQLite exact reference lookup]
 D --> F[Allowlisted repair plan]
 E --> F
 F --> G[Optional Vertex Gemini plan verification]
 G --> H[Deterministic XML patch]
 H --> I[Protected field checks]
 I --> J[Candidate and post-repair review dialog]
 J --> K[Approve / Reject / Edit / Chat]
 K --> L[Unverified local feedback log]
```
Offline skips Gemini. Missing evidence or reference data blocks candidate generation. Original status and amounts are preserved. Gemini selects from a precomputed allowed plan; it does not independently discover new repair rules. No payment release or live integration.

## Folder structure
```
Galileo_V3_2/
  app.py                 Browser UI and HTTP endpoints
  engine.py              Retrieval, plan, patch and validation
  config.yaml            JSON-compatible YAML defaults
  config.py              Environment overrides and ADC
  generate.py            Synthetic data generator
  evaluate.py            Synthetic regression tests
  evaluation.txt         Recorded test output
  requirements.txt       Optional cloud dependencies
  Dockerfile             Non-root container
  .dockerignore          Build exclusions
  run_cloudshell.sh      Cloud Shell launcher
  deploy_cloudrun.sh     Authenticated deployment helper
  knowledge_base/
    historical/          1,000 before/after pairs
    evaluation/          100 held-out synthetic pairs
    cases.json           Searchable case signatures
    reference.sqlite     Exact reference lookups
    rules.json           Executable synthetic repair rules
    *_dictionary.json    Error/status starter definitions
    repair_patterns.json Candidate patterns
    business_rules.json Illustrative policies
    iso20022.json        Message descriptions
    xml_schema.json      Simplified structure description
    sop.json             Starter SOP
    feedback.json        Starter feedback
  README.md
  ARCHITECTURE.md
```

## Cloud deployment
Cloud Shell uses ADC; Cloud Run uses attached service account with Vertex AI permissions. Configure project, location and model through environment variables. Bind to PORT=8080. Cloud Run IAM restricts invocation; verify effective IAM. Local sessions and logs are ephemeral. Production requires durable storage, per-user authorization, audit controls, secure XML/XSD validation, independent maker-checker and actual integration APIs.

## Target enrichment (not implemented)
Vertex embeddings + vector store for historical pairs, SOPs and patterns; metadata filtering by message type/entity; exact master-data queries; versioned rules; independently verified outcomes and governed pattern consolidation. Request 30–50 anonymized repair pairs, original inbound messages, error/status dictionaries, 10–20 patterns, internal XSD and mapping, eligibility rules, reference schemas, SOPs, failed outcomes and API contracts. Synthetic records are not actual historical evidence.
