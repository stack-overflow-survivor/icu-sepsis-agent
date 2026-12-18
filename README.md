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

# ICU Sepsis Early Warning Agent

Monitors ICU vitals, scores sepsis risk, and alerts rapid response teams through n8n.

**Status:** Working prototype | **Stack:** Python, Gradio, n8n | **Run:** `python app.py`

[What It Does](#what-it-does) · [Workflow Architecture](#workflow-architecture) · [Clinical Alert Levels](#clinical-alert-levels) · [Project Structure](#project-structure)

## What It Does

* **Vitals polling**: Fetches heart rate, respiratory rate, blood pressure, temperature, GCS, WBC, and lactate on a schedule
* **Sepsis scoring**: Calculates qSOFA and SIRS scores from the fetched vitals
* **Clinical brief**: Uses GPT 4o mini to draft an action plan for alert cases
* **Alert chain**: Pages the rapid response team and notifies the physician and ICU Slack channel

## Workflow Architecture

The n8n workflow polls an EMR endpoint every 15 minutes, scores each patient, and routes alert cases to PagerDuty, email, and Slack. The Gradio app demonstrates the scoring and alert flow.

```mermaid
flowchart TD
    A[Schedule Trigger] --> B[Fetch ICU Vitals]
    B --> C[Calculate qSOFA and SIRS]
    C --> D{Sepsis Alert}
    D -->|YES| E[Draft Clinical Brief]
    E --> F[Page Rapid Response Team]
    F --> G[Email Physician]
    G --> H[Alert ICU Slack Channel]
    D -->|NO| I[Log All Clear]
```

## Clinical Alert Levels

| Level | Criteria | Response |
| --- | --- | --- |
| Septic shock | qSOFA at least 2 and lactate above 2.0 mmol per liter | Page, email, and Slack alert |
| Sepsis | qSOFA at least 2 and SIRS at least 2 | Page, email, and Slack alert |
| SIRS | SIRS criteria at least 2 | Page, email, and Slack alert |
| All clear | No criteria met | Logged |

## Setup

* **Install**: Run `pip install -r requirements.txt`
* **Secret**: Add `OPENAI_API_KEY` in the Hugging Face Space settings for the live tab
* **Workflow**: Set the EMR endpoint, PagerDuty key, and Gmail and Slack credentials in n8n
* **Run locally**: Run `python app.py`

## Project Structure

```text
icu-sepsis-agent/
  app.py
  requirements.txt
  README.md
```

Built by Aravind Kumar. More systems at github.com/stack-overflow-survivor

Part of a public AI engineering portfolio covering serving, agents, retrieval, and evaluation.
