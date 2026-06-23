---
title: ICU Early Warning & Sepsis Prediction Agent
emoji: 🏥
colorFrom: red
colorTo: indigo
sdk: gradio
sdk_version: 5.9.1
short_description: AI sepsis detection and rapid response alerting
---

# ICU Early Warning & Sepsis Prediction Agent

An AI-powered clinical decision support tool that monitors ICU patient vitals in real time, computes qSOFA and SIRS scores, classifies sepsis severity, and generates actionable clinical briefs using GPT-4.

## Features

- **Automated Scoring**: Computes qSOFA (0–3) and SIRS (0–4) criteria from raw vitals
- **Alert Classification**: SEPTIC_SHOCK / SEPSIS / SIRS / ALL_CLEAR
- **AI Clinical Briefs**: GPT-4 generated narrative summaries with recommended interventions
- **Pre-computed Demo**: 5 realistic ICU scenarios — no API key required
- **Live Analysis**: Full real-time scoring with your own OpenAI key

## Scoring Logic

**qSOFA** (≥2 = high suspicion):
- Altered mentation (GCS < 15): +1
- Respiratory rate ≥ 22: +1
- Systolic BP ≤ 100: +1

**SIRS** (≥2 = SIRS criteria met):
- Temp < 36°C or > 38°C: +1
- Heart rate > 90: +1
- Respiratory rate > 20: +1
- WBC < 4 or > 12 k/µL: +1

**Alert Levels**:
- SEPTIC_SHOCK: qSOFA ≥ 2 AND Lactate > 2 AND SBP ≤ 100
- SEPSIS: qSOFA ≥ 2 AND SIRS ≥ 2
- SIRS: SIRS ≥ 2
- ALL_CLEAR: No criteria met

## n8n Workflow

This agent is powered by an n8n automation workflow:
[View Workflow](https://aravind5.app.n8n.cloud/workflow/JULM4ArOpVuV5gxy)

## Tech Stack

- **Frontend**: Gradio 5.9.1
- **AI**: OpenAI GPT-4o
- **Orchestration**: n8n
- **Scoring**: Python clinical logic
