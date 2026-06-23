import gradio as gr
from openai import OpenAI

# ---------------------------------------------------------------------------
# Clinical scoring helpers
# ---------------------------------------------------------------------------

def compute_qsofa(resp_rate, sbp, gcs):
    score = 0
    if resp_rate >= 22:
        score += 1
    if sbp <= 100:
        score += 1
    if gcs < 15:
        score += 1
    return score


def compute_sirs(heart_rate, resp_rate, temp, wbc):
    score = 0
    if temp < 36.0 or temp > 38.0:
        score += 1
    if heart_rate > 90:
        score += 1
    if resp_rate > 20:
        score += 1
    if wbc < 4.0 or wbc > 12.0:
        score += 1
    return score


def classify_alert(qsofa, sirs, sbp, lactate):
    if qsofa >= 2 and lactate > 2.0 and sbp <= 100:
        return "SEPTIC_SHOCK"
    if qsofa >= 2 and sirs >= 2:
        return "SEPSIS"
    if sirs >= 2:
        return "SIRS"
    return "ALL_CLEAR"


ALERT_STYLES = {
    "SEPTIC_SHOCK": {
        "bg": "rgba(239,68,68,0.18)",
        "border": "#ef4444",
        "badge_bg": "rgba(239,68,68,0.35)",
        "badge_color": "#fca5a5",
        "title_color": "#fca5a5",
        "icon": "🚨",
    },
    "SEPSIS": {
        "bg": "rgba(234,88,12,0.20)",
        "border": "#ea580c",
        "badge_bg": "rgba(234,88,12,0.35)",
        "badge_color": "#fdba74",
        "title_color": "#fdba74",
        "icon": "⚠️",
    },
    "SIRS": {
        "bg": "rgba(234,179,8,0.18)",
        "border": "#eab308",
        "badge_bg": "rgba(234,179,8,0.30)",
        "badge_color": "#fde047",
        "title_color": "#fde047",
        "icon": "🔶",
    },
    "ALL_CLEAR": {
        "bg": "rgba(34,197,94,0.15)",
        "border": "#22c55e",
        "badge_bg": "rgba(34,197,94,0.25)",
        "badge_color": "#86efac",
        "title_color": "#86efac",
        "icon": "✅",
    },
}


def build_patient_card(name, room, hr, rr, sbp, temp, gcs, wbc, lactate, qsofa, sirs, alert, brief):
    s = ALERT_STYLES[alert]
    vitals_html = f"""
    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:14px 0;">
      {''.join([
        f'<div style="background:rgba(255,255,255,0.06);border-radius:8px;padding:10px 12px;text-align:center;">'
        f'<div style="font-size:11px;color:#94a3b8;text-transform:uppercase;letter-spacing:.05em;">{label}</div>'
        f'<div style="font-size:20px;font-weight:700;color:#e2e8f0;margin-top:4px;">{value}</div>'
        f'<div style="font-size:10px;color:#64748b;">{unit}</div></div>'
        for label, value, unit in [
            ("Heart Rate", hr, "bpm"),
            ("Resp Rate", rr, "br/min"),
            ("SBP", sbp, "mmHg"),
            ("Temp", f"{temp:.1f}", "°C"),
            ("GCS", gcs, "/15"),
            ("WBC", f"{wbc:.1f}", "k/µL"),
            ("Lactate", f"{lactate:.1f}", "mmol/L"),
            ("Room", room, ""),
        ]
      ])}
    </div>"""

    scores_html = f"""
    <div style="display:flex;gap:12px;margin:12px 0;">
      <div style="background:rgba(99,102,241,0.20);border:1px solid rgba(99,102,241,0.4);border-radius:8px;
                  padding:10px 18px;text-align:center;">
        <div style="font-size:11px;color:#a5b4fc;text-transform:uppercase;letter-spacing:.05em;">qSOFA</div>
        <div style="font-size:28px;font-weight:800;color:#c7d2fe;">{qsofa}<span style="font-size:14px;color:#6366f1;">/3</span></div>
      </div>
      <div style="background:rgba(168,85,247,0.18);border:1px solid rgba(168,85,247,0.4);border-radius:8px;
                  padding:10px 18px;text-align:center;">
        <div style="font-size:11px;color:#d8b4fe;text-transform:uppercase;letter-spacing:.05em;">SIRS</div>
        <div style="font-size:28px;font-weight:800;color:#e9d5ff;">{sirs}<span style="font-size:14px;color:#a855f7;">/4</span></div>
      </div>
      <div style="background:{s['badge_bg']};border:1px solid {s['border']};border-radius:8px;
                  padding:10px 22px;text-align:center;flex:1;">
        <div style="font-size:11px;color:{s['badge_color']};text-transform:uppercase;letter-spacing:.05em;">Alert Level</div>
        <div style="font-size:20px;font-weight:800;color:{s['badge_color']};margin-top:4px;">{s['icon']} {alert.replace('_',' ')}</div>
      </div>
    </div>"""

    return f"""
    <div style="background:{s['bg']};border:1px solid {s['border']};border-radius:14px;
                padding:20px 24px;margin-bottom:20px;font-family:'Inter',sans-serif;">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:4px;">
        <h2 style="margin:0;font-size:20px;color:{s['title_color']};font-weight:700;">{s['icon']} {name}</h2>
        <span style="background:{s['badge_bg']};color:{s['badge_color']};border-radius:20px;
                     padding:4px 14px;font-size:12px;font-weight:600;border:1px solid {s['border']};">
          Room {room}
        </span>
      </div>
      <div style="height:1px;background:rgba(255,255,255,0.08);margin:12px 0;"></div>
      {vitals_html}
      {scores_html}
      <div style="background:rgba(0,0,0,0.25);border-left:3px solid {s['border']};border-radius:0 8px 8px 0;
                  padding:14px 16px;margin-top:12px;">
        <div style="font-size:11px;color:#94a3b8;text-transform:uppercase;letter-spacing:.05em;margin-bottom:6px;">
          Clinical Brief
        </div>
        <div style="font-size:14px;color:#cbd5e1;line-height:1.6;">{brief}</div>
      </div>
    </div>"""


# ---------------------------------------------------------------------------
# Pre-computed demo scenarios
# ---------------------------------------------------------------------------

DEMO_PATIENTS = [
    {
        "name": "James Whitfield",
        "room": "ICU-3",
        "hr": 118, "rr": 26, "sbp": 82, "temp": 39.4,
        "gcs": 12, "wbc": 18.2, "lactate": 4.1,
        "brief": (
            "Patient presents with hemodynamic compromise consistent with septic shock. "
            "Suspected source: gram-negative bacteremia. Immediate actions: obtain blood cultures x2, "
            "initiate broad-spectrum antibiotics (pip-tazo + vancomycin), aggressive IV fluid resuscitation "
            "(30 mL/kg crystalloid), vasopressor support if MAP <65 mmHg. ICU attending and ID consult STAT."
        ),
    },
    {
        "name": "Maria Santos",
        "room": "ICU-7",
        "hr": 104, "rr": 23, "sbp": 96, "temp": 38.8,
        "gcs": 14, "wbc": 14.6, "lactate": 1.8,
        "brief": (
            "Clinical picture consistent with early sepsis, likely pulmonary source given tachypnea and fever. "
            "Recommend: chest X-ray, sputum culture, urine culture, CBC with differential. "
            "Initiate empiric antibiotics within 1 hour. Monitor for hemodynamic deterioration. "
            "Increase monitoring frequency to Q1h vitals."
        ),
    },
    {
        "name": "David Chen",
        "room": "ICU-11",
        "hr": 96, "rr": 21, "sbp": 110, "temp": 37.2,
        "gcs": 15, "wbc": 3.6, "lactate": 0.9,
        "brief": (
            "Meets SIRS criteria primarily due to leukopenia and mild tachycardia. No clear infectious source "
            "identified at this time. Consider non-infectious causes: pancreatitis, autoimmune process, "
            "medication reaction. Trend CBC q6h. Maintain current supportive care. No antibiotics indicated "
            "unless clinical picture changes."
        ),
    },
    {
        "name": "Elena Petrov",
        "room": "ICU-2",
        "hr": 88, "rr": 16, "sbp": 128, "temp": 37.1,
        "gcs": 15, "wbc": 8.4, "lactate": 0.7,
        "brief": (
            "Vitals stable. No sepsis criteria met. Patient recovering well post-operatively. "
            "Continue standard monitoring Q4h. Encourage early ambulation and incentive spirometry. "
            "Nutritional support on track. Planned step-down to PCU tomorrow pending continued stability."
        ),
    },
    {
        "name": "Robert Okafor",
        "room": "ICU-5",
        "hr": 122, "rr": 28, "sbp": 78, "temp": 40.1,
        "gcs": 10, "wbc": 22.4, "lactate": 5.3,
        "brief": (
            "Critical presentation: severe septic shock with multi-organ dysfunction. High lactate indicates "
            "profound tissue hypoperfusion. Suspected intra-abdominal source — emergent surgical consult required. "
            "Norepinephrine initiated. Target MAP ≥65. Repeat lactate in 2 hours post-resuscitation. "
            "Consider early vasopressin add-on. SOFA score assessment recommended."
        ),
    },
]


def render_demo_tab():
    cards_html = ""
    for p in DEMO_PATIENTS:
        qsofa = compute_qsofa(p["rr"], p["sbp"], p["gcs"])
        sirs = compute_sirs(p["hr"], p["rr"], p["temp"], p["wbc"])
        alert = classify_alert(qsofa, sirs, p["sbp"], p["lactate"])
        cards_html += build_patient_card(
            p["name"], p["room"], p["hr"], p["rr"], p["sbp"],
            p["temp"], p["gcs"], p["wbc"], p["lactate"],
            qsofa, sirs, alert, p["brief"]
        )
    return cards_html


# ---------------------------------------------------------------------------
# Live analysis
# ---------------------------------------------------------------------------

def run_live_analysis(name, room, hr, rr, sbp, temp, gcs, wbc, lactate, api_key):
    if not api_key or not api_key.strip():
        return "<div style='color:#fca5a5;padding:20px;'>Please enter your OpenAI API key.</div>"

    qsofa = compute_qsofa(rr, sbp, gcs)
    sirs = compute_sirs(hr, rr, temp, wbc)
    alert = classify_alert(qsofa, sirs, sbp, lactate)

    try:
        client = OpenAI(api_key=api_key.strip())
        prompt = f"""You are a senior ICU physician. Write a concise clinical brief (3-4 sentences) for a patient
with the following presentation. Be specific about suspected source, immediate interventions, and monitoring.

Patient: {name}, Room {room}
Vitals: HR={hr} bpm, RR={rr} br/min, SBP={sbp} mmHg, Temp={temp}°C, GCS={gcs}
Labs: WBC={wbc} k/µL, Lactate={lactate} mmol/L
Computed Scores: qSOFA={qsofa}/3, SIRS={sirs}/4
Alert Classification: {alert}

Write the clinical brief directly without any preamble."""

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.3,
        )
        brief = response.choices[0].message.content.strip()
    except Exception as e:
        brief = f"AI brief unavailable: {str(e)}"

    return build_patient_card(name, room, hr, rr, sbp, temp, gcs, wbc, lactate,
                              qsofa, sirs, alert, brief)


# ---------------------------------------------------------------------------
# How It Works tab
# ---------------------------------------------------------------------------

HOW_IT_WORKS_HTML = """
<div style="font-family:'Inter',sans-serif;color:#e2e8f0;max-width:860px;margin:0 auto;padding:8px;">

  <h2 style="color:#a5b4fc;font-size:22px;margin-bottom:6px;">System Architecture</h2>
  <p style="color:#94a3b8;line-height:1.7;margin-bottom:20px;">
    The ICU Early Warning Agent is a real-time clinical decision support system combining deterministic
    medical scoring algorithms with GPT-4 narrative generation, orchestrated via an n8n automation workflow.
  </p>

  <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:24px;">
    <div style="background:rgba(99,102,241,0.15);border:1px solid rgba(99,102,241,0.3);border-radius:12px;padding:18px;">
      <h3 style="color:#a5b4fc;margin:0 0 10px;">qSOFA Scoring</h3>
      <ul style="color:#cbd5e1;line-height:1.8;margin:0;padding-left:18px;">
        <li>Altered mentation (GCS &lt; 15): <span style="color:#c7d2fe;font-weight:600;">+1</span></li>
        <li>Respiratory rate ≥ 22: <span style="color:#c7d2fe;font-weight:600;">+1</span></li>
        <li>Systolic BP ≤ 100 mmHg: <span style="color:#c7d2fe;font-weight:600;">+1</span></li>
        <li style="margin-top:8px;color:#a5b4fc;">Score ≥ 2 → High suspicion</li>
      </ul>
    </div>
    <div style="background:rgba(168,85,247,0.15);border:1px solid rgba(168,85,247,0.3);border-radius:12px;padding:18px;">
      <h3 style="color:#d8b4fe;margin:0 0 10px;">SIRS Criteria</h3>
      <ul style="color:#cbd5e1;line-height:1.8;margin:0;padding-left:18px;">
        <li>Temp &lt; 36°C or &gt; 38°C: <span style="color:#e9d5ff;font-weight:600;">+1</span></li>
        <li>Heart rate &gt; 90 bpm: <span style="color:#e9d5ff;font-weight:600;">+1</span></li>
        <li>Respiratory rate &gt; 20: <span style="color:#e9d5ff;font-weight:600;">+1</span></li>
        <li>WBC &lt; 4 or &gt; 12 k/µL: <span style="color:#e9d5ff;font-weight:600;">+1</span></li>
        <li style="margin-top:8px;color:#d8b4fe;">Score ≥ 2 → SIRS criteria met</li>
      </ul>
    </div>
  </div>

  <div style="background:rgba(15,23,42,0.6);border:1px solid rgba(255,255,255,0.1);border-radius:12px;padding:18px;margin-bottom:20px;">
    <h3 style="color:#e2e8f0;margin:0 0 14px;">Alert Classification Logic</h3>
    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px;">
      <div style="background:rgba(239,68,68,0.18);border:1px solid #ef4444;border-radius:8px;padding:12px;text-align:center;">
        <div style="font-size:18px;">🚨</div>
        <div style="color:#fca5a5;font-weight:700;font-size:13px;margin:4px 0;">SEPTIC SHOCK</div>
        <div style="color:#94a3b8;font-size:11px;">qSOFA≥2 + Lactate&gt;2 + SBP≤100</div>
      </div>
      <div style="background:rgba(234,88,12,0.20);border:1px solid #ea580c;border-radius:8px;padding:12px;text-align:center;">
        <div style="font-size:18px;">⚠️</div>
        <div style="color:#fdba74;font-weight:700;font-size:13px;margin:4px 0;">SEPSIS</div>
        <div style="color:#94a3b8;font-size:11px;">qSOFA≥2 AND SIRS≥2</div>
      </div>
      <div style="background:rgba(234,179,8,0.18);border:1px solid #eab308;border-radius:8px;padding:12px;text-align:center;">
        <div style="font-size:18px;">🔶</div>
        <div style="color:#fde047;font-weight:700;font-size:13px;margin:4px 0;">SIRS</div>
        <div style="color:#94a3b8;font-size:11px;">SIRS ≥ 2</div>
      </div>
      <div style="background:rgba(34,197,94,0.15);border:1px solid #22c55e;border-radius:8px;padding:12px;text-align:center;">
        <div style="font-size:18px;">✅</div>
        <div style="color:#86efac;font-weight:700;font-size:13px;margin:4px 0;">ALL CLEAR</div>
        <div style="color:#94a3b8;font-size:11px;">No criteria met</div>
      </div>
    </div>
  </div>

  <div style="background:rgba(15,23,42,0.6);border:1px solid rgba(255,255,255,0.1);border-radius:12px;padding:18px;">
    <h3 style="color:#e2e8f0;margin:0 0 10px;">n8n Workflow Automation</h3>
    <p style="color:#94a3b8;line-height:1.7;margin:0 0 12px;">
      The backend n8n workflow handles data ingestion from EMR/HL7 feeds, triggers real-time scoring,
      routes alerts to clinical staff via PagerDuty/Slack, and logs events to the audit trail.
    </p>
    <a href="https://aravind5.app.n8n.cloud/workflow/PLACEHOLDER_ICU"
       style="display:inline-block;background:rgba(99,102,241,0.25);border:1px solid rgba(99,102,241,0.5);
              color:#a5b4fc;text-decoration:none;padding:8px 18px;border-radius:8px;font-size:14px;">
      View n8n Workflow →
    </a>
  </div>

  <p style="color:#475569;font-size:12px;margin-top:20px;text-align:center;">
    For research and educational purposes only. Not intended for direct clinical use without physician oversight.
  </p>
</div>
"""

# ---------------------------------------------------------------------------
# Gradio UI
# ---------------------------------------------------------------------------

with gr.Blocks(theme=gr.themes.Soft(), title="ICU Early Warning & Sepsis Prediction Agent") as demo:

    gr.HTML("""
    <div style="text-align:center;padding:24px 0 16px;font-family:'Inter',sans-serif;">
      <div style="font-size:48px;margin-bottom:8px;">🏥</div>
      <h1 style="margin:0;font-size:28px;font-weight:800;
                 background:linear-gradient(135deg,#ef4444,#6366f1);
                 -webkit-background-clip:text;-webkit-text-fill-color:transparent;">
        ICU Early Warning &amp; Sepsis Prediction Agent
      </h1>
      <p style="color:#94a3b8;margin:8px 0 0;font-size:15px;">
        Real-time qSOFA · SIRS scoring · AI-powered clinical briefs · Rapid response alerting
      </p>
    </div>
    """)

    with gr.Tabs():

        # ── TAB 1: Live Demo ────────────────────────────────────────────────
        with gr.Tab("🔴 Live Demo — 5 ICU Scenarios"):
            gr.HTML("""
            <p style="color:#94a3b8;font-size:14px;margin:4px 0 16px;">
              Pre-computed scenarios — no API key required. Scroll through all 5 patient cases.
            </p>""")
            demo_output = gr.HTML(value=render_demo_tab())

        # ── TAB 2: Live Analysis ────────────────────────────────────────────
        with gr.Tab("⚡ Live Analysis"):
            gr.HTML("""
            <p style="color:#94a3b8;font-size:14px;margin:4px 0 16px;">
              Enter patient vitals to compute real-time sepsis risk and generate an AI clinical brief.
            </p>""")

            with gr.Row():
                with gr.Column(scale=1):
                    pt_name = gr.Textbox(label="Patient Name", value="John Doe")
                    pt_room = gr.Textbox(label="Room / Bed", value="ICU-1")
                    hr_in = gr.Slider(40, 200, value=105, step=1, label="Heart Rate (bpm)")
                    rr_in = gr.Slider(8, 40, value=24, step=1, label="Respiratory Rate (br/min)")
                    sbp_in = gr.Slider(60, 200, value=90, step=1, label="Systolic BP (mmHg)")
                    temp_in = gr.Slider(35.0, 41.0, value=38.9, step=0.1, label="Temperature (°C)")
                    gcs_in = gr.Slider(3, 15, value=13, step=1, label="GCS Score")
                    wbc_in = gr.Slider(1.0, 30.0, value=15.5, step=0.1, label="WBC (k/µL)")
                    lac_in = gr.Slider(0.0, 10.0, value=2.4, step=0.1, label="Lactate (mmol/L)")
                    api_key_in = gr.Textbox(type="password", label="OpenAI API Key",
                                            placeholder="sk-...")
                    submit_btn = gr.Button("Analyze Patient", variant="primary")

                with gr.Column(scale=2):
                    live_output = gr.HTML(
                        value="<div style='color:#475569;padding:30px;text-align:center;font-size:15px;'>"
                              "Patient analysis will appear here after submission.</div>"
                    )

            submit_btn.click(
                fn=run_live_analysis,
                inputs=[pt_name, pt_room, hr_in, rr_in, sbp_in, temp_in,
                        gcs_in, wbc_in, lac_in, api_key_in],
                outputs=live_output,
            )

        # ── TAB 3: How It Works ─────────────────────────────────────────────
        with gr.Tab("📐 How It Works"):
            gr.HTML(HOW_IT_WORKS_HTML)

if __name__ == "__main__":
    demo.launch()
