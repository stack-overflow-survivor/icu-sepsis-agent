---
title: ICU Early Warning & Sepsis Prediction Agent
emoji: 🏥
colorFrom: red
colorTo: indigo
sdk: gradio
sdk_version: 5.9.1
app_file: app.py
pinned: false
license: mit
short_description: AI sepsis detection and rapid response alerting
python_version: "3.10"
---

# 🏥 ICU Early Warning & Sepsis Prediction Agent

> 🔗 **[Live n8n Workflow](https://aravind5.app.n8n.cloud/workflow/JULM4ArOpVuV5gxy)**

An n8n-powered clinical automation agent that monitors ICU patient vitals every 15 minutes, calculates qSOFA and SIRS sepsis scores, and triggers a full rapid response chain — PagerDuty page, physician email, and ICU Slack alert — before a patient deteriorates.

## What It Does

The agent polls your EMR system every 15 minutes and automatically:

1. **Fetches live ICU vitals** — heart rate, respiratory rate, SBP, temperature, GCS, WBC, and lactate
2. **Calculates qSOFA score** — validated 3-point bedside sepsis screening (altered mentation, RR, SBP)
3. **Calculates SIRS criteria** — 4-point systemic inflammatory response score
4. **Classifies alert level** — SEPTIC_SHOCK, SEPSIS, SIRS, or ALL_CLEAR
5. **Generates AI clinical brief** — GPT-4o-mini drafts a Surviving Sepsis Campaign-aligned action plan
6. **Pages rapid response team** — PagerDuty critical alert with patient details and scores
7. **Emails attending physician** — full vitals, scores, and recommended orders
8. **Posts to Slack** — #icu-rapid-response with immediate action checklist

## n8n Workflow Architecture

```mermaid
flowchart TD
    A[Schedule Trigger\nEvery 15 Minutes] --> B[Fetch ICU Vitals\nEMR API]
    B --> C[Calculate Sepsis Scores\nqSOFA + SIRS + Lactate]
    C --> D{Sepsis Alert\nTriggered?}
    D -->|YES| E[Generate Clinical Brief\nGPT-4o-mini]
    E --> F[Extract Alert Data\nSet Node]
    F --> G[Trigger PagerDuty\nCritical Page]
    G --> H[Email Attending Physician\nGmail]
    H --> I[Alert ICU Team\nSlack #icu-rapid-response]
    D -->|NO| J[Log All Clear\nTimestamp + Patient Count]
```

## Setup Instructions

### 1. Clone or fork this Space

```bash
git clone https://huggingface.co/spaces/Darkweb007/icu-sepsis-agent
cd icu-sepsis-agent
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Secrets

In your Hugging Face Space settings, add the following secret:

| Secret Name | Description | Required |
|---|---|---|
| `OPENAI_API_KEY` | OpenAI API key for GPT-4o-mini | Yes (for Tab 2) |

Navigate to: **Space Settings → Variables and Secrets → New Secret**

### 4. Run locally

```bash
python app.py
```

### 5. Deploy to HF Spaces

Push to your Space repository — it will build and deploy automatically.

## n8n Integration

To connect this UI to a real n8n workflow:

1. Open the live n8n workflow linked above
2. Set your EMR API endpoint and token in the HTTP Request node
3. Set your PagerDuty integration key in the PagerDuty node
4. Add Gmail OAuth2 and Slack OAuth2 credentials
5. Set physician email and Slack channel ID in the placeholder nodes
6. Activate the workflow — it will poll every 15 minutes automatically

## Supported Systems

| System | Action |
|---|---|
| EMR / EHR | Fetch live ICU patient vitals via REST API |
| PagerDuty | Critical incident page to rapid response team |
| Gmail | Physician notification with full clinical brief |
| Slack | ICU team alert to #icu-rapid-response channel |
| OpenAI GPT-4o-mini | Clinical brief and recommended orders generation |

## Clinical Alert Levels

| Level | Criteria | Response |
|---|---|---|
| 🔴 SEPTIC_SHOCK | qSOFA ≥ 2 AND Lactate > 2.0 mmol/L | PagerDuty + Email + Slack |
| 🟠 SEPSIS | qSOFA ≥ 2 AND SIRS ≥ 2 | PagerDuty + Email + Slack |
| 🟡 SIRS | SIRS criteria ≥ 2 | PagerDuty + Email + Slack |
| 🟢 ALL_CLEAR | No criteria met | Logged silently |

## License

MIT
