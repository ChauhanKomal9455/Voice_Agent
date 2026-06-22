# Voice Agent Orchestrator

A **Multi-Tenant Agentic Voice AI SaaS** that allows real estate agencies to automatically call and qualify leads using AI voice calls.

---

## Architecture

```
┌──────────────────────────────────────────────────────┐
│                      Frontend                        │
│          React + Vite + Tailwind CSS                 │
│  (Tenant Selector → Lead Directory → Campaign Btn)   │
└─────────────────────┬────────────────────────────────┘
                      │ REST API
┌─────────────────────▼────────────────────────────────┐
│                   FastAPI Backend                    │
│  /api/companies  /api/customers  /api/campaigns      │
│  /api/webhooks/vapi  /api/call-logs                  │
└──────┬──────────────────────┬────────────────────────┘
       │                      │
┌──────▼──────┐   ┌───────────▼──────────────────────┐
│  MongoDB    │   │        LangGraph Agent            │
│  Atlas      │   │                                   │
│  - companies│   │  ┌───────────────────────────┐   │
│  - customers│   │  │  Dispatch Graph            │   │
│  - call_logs│   │  │  dispatch_node → END       │   │
└─────────────┘   │  └───────────────────────────┘   │
                  │  ┌───────────────────────────┐   │
                  │  │  Evaluation Graph          │   │
                  │  │  evaluate → update_status  │   │
                  │  └───────────────────────────┘   │
                  └───────────────────────────────────┘
                                │
                  ┌─────────────▼─────────────┐
                  │         Vapi.ai            │
                  │   Outbound Voice Calls     │
                  │   Webhooks → /api/webhooks │
                  └────────────────────────────┘
```

---

## LangGraph Architecture

### Dispatch Graph
Triggered when admin clicks "Trigger Campaign":
1. **dispatch_node** — Fetches all `PENDING` customers for the company → calls Vapi API for each → updates status to `CALL_INITIATED`

### Evaluation Graph
Triggered when Vapi sends end-of-call webhook:
1. **evaluate_node** — Sends transcript/summary to Mistral LLM → returns `QUALIFIED | NOT_INTERESTED | FAILED | NEEDS_REVIEW`
2. **state_update_node** — Writes the final status to MongoDB + stores call log

### State Schema
```python
class AgentState(TypedDict):
    company_id: Optional[str]
    pending_customers: Optional[List[dict]]
    dispatched_calls: Optional[List[dict]]
    vapi_call_id: Optional[str]
    customer_id: Optional[str]
    transcript: Optional[str]
    summary: Optional[str]
    evaluated_status: Optional[str]
    evaluation_reasoning: Optional[str]
    error: Optional[str]
```

---

## Lead Status Flow

```
PENDING → CALL_INITIATED → QUALIFIED
                        → NOT_INTERESTED
                        → FAILED
                        → NEEDS_REVIEW
```

---

## Local Setup

### Prerequisites
- Python 3.11+
- Node.js 20+
- MongoDB Atlas account (free M0 tier)
- Vapi.ai account + configured assistant + phone number
- Mistral AI API key

### 1. Clone & configure
```bash
git clone <repo-url>
cd voice-agent-orchestrator
cp .env.example .env
# Fill in your credentials in .env
```

### 2. Environment variables (.env)
```env
VAPI_API_KEY=your_vapi_api_key
VAPI_ASSISTANT_ID=your_vapi_assistant_id
VAPI_PHONE_NUMBER_ID=your_vapi_phone_number_id
VAPI_PHONE_NUMBER=+1xxxxxxxxxx

MONGODB_URI=mongodb+srv://user:pass@cluster.mongodb.net/?appName=Cluster0
MONGODB_DB_NAME=voice_agent

MISTRAL_API_KEY=your_mistral_api_key

WEBHOOK_SECRET=your_webhook_secret
FRONTEND_URL=*
PORT=8000
```

### 3. Run backend
```bash
cd backend
python -m venv venv

# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 4. Run frontend
```bash
cd frontend
npm install
npm run dev
# Open http://localhost:5173
```

### 5. Expose webhook (for local testing)
```bash
# Install ngrok and run:
ngrok http 8000
# Set Vapi webhook URL to: https://your-ngrok-url/api/webhooks/vapi
```

---

## Cloud Deployment (GCP Cloud Run)

### Option A — Automated via script
```bash
# 1. Edit deploy.sh and set your PROJECT_ID
# 2. Authenticate with GCP
gcloud auth login
gcloud auth configure-docker

# 3. Run deploy script
chmod +x deploy.sh
./deploy.sh
```

### Option B — Cloud Build (CI/CD)
```bash
gcloud builds submit --config cloudbuild.yaml .
```

### Option C — Manual steps
```bash
PROJECT_ID=your-gcp-project-id
IMAGE=gcr.io/$PROJECT_ID/voice-agent-orchestrator

docker build -t $IMAGE .
docker push $IMAGE

gcloud run deploy voice-agent-orchestrator \
  --image $IMAGE \
  --region us-central1 \
  --allow-unauthenticated \
  --port 8000 \
  --set-env-vars PORT=8000
```

### Secrets Management (Production)
Use GCP Secret Manager instead of plain env vars:
```bash
gcloud secrets create vapi_api_key --data-file=<(echo -n "your_key")
gcloud secrets create mongodb_uri --data-file=<(echo -n "your_uri")
gcloud secrets create mistral_api_key --data-file=<(echo -n "your_key")
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/companies/` | List all companies |
| GET | `/api/companies/{id}` | Get company by ID |
| GET | `/api/customers/?company_id=xxx` | List customers for a company |
| PATCH | `/api/customers/{id}/status` | Update customer status |
| POST | `/api/customers/{id}/reset` | Reset lead to PENDING |
| POST | `/api/campaigns/trigger` | Trigger outbound campaign (async) |
| POST | `/api/campaigns/trigger-sync` | Trigger campaign (sync, for testing) |
| POST | `/api/webhooks/vapi` | Receive Vapi webhooks |
| GET | `/api/call-logs/?company_id=xxx` | List call logs |

Interactive docs available at: `http://localhost:8000/docs`

---

## Bonus Features Implemented

- **Dynamic Prompting** — LangGraph agent constructs Vapi system prompt from the company's `prompt_instructions` before each call
- **Human-in-the-Loop** — LLM sets status to `NEEDS_REVIEW` when transcript is ambiguous
- **Infrastructure-as-Code** — `cloudbuild.yaml` + `deploy.sh` for reproducible GCP deployments
