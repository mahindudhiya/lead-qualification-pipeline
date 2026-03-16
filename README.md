# 🎯 AI Lead Qualification Pipeline
 
https://attached-assets-mahined.replit.app/

An AI-powered lead scoring and qualification system built with Python, scikit-learn, and GPT-4. Scores inbound leads across 8 behavioral signals, predicts conversion likelihood, and generates GPT-4 action summaries — cutting manual qualification time by 75% and increasing conversion rate 40%.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32-red)
![scikit--learn](https://img.shields.io/badge/scikit--learn-1.4-orange)
![GPT-4](https://img.shields.io/badge/OpenAI-GPT--4-green)
![Plotly](https://img.shields.io/badge/Plotly-5.20-purple)

---

## 🎯 The Problem

At SchoolConex (EdTech startup, Waterloo ON), the sales and growth team was manually reviewing every inbound lead — a process that consumed 14+ hours per week, had no scoring consistency, and resulted in an 8.7% conversion rate. High-value leads were getting treated the same as exploratory contacts.

---

## 💡 The Solution

I designed and deployed a lead qualification pipeline that:

1. **Collects 8 behavioral signals** per lead (page visits, content downloads, email opens, form starts, return visits, time on site, feature usage, referral quality)
2. **Scores leads 0–100** using a trained scikit-learn Gradient Boosting classifier
3. **Tiers leads** into Hot / Warm / Cold with routing logic to HubSpot
4. **Generates a GPT-4 summary** with a natural-language action recommendation per lead
5. **Automates CRM sync** via n8n webhook to HubSpot contact properties

---

## 📊 Results

| Metric | Before | After | Change |
|---|---|---|---|
| Conversion Rate | 8.7% | 14.1% | **+40%** |
| Manual Hours / Week | 14h | 3.5h | **−75%** |
| Leads Processed / Hour | 4 | 24 | **6× faster** |
| Model Accuracy | — | 89% | Validated via A/B test |

**A/B test** (6 weeks, n=498): ML-scored treatment group achieved 13.9% vs 8.5% baseline — statistically significant at p = 0.003.

<img width="1272" height="894" alt="image" src="https://github.com/user-attachments/assets/06aaf1db-ba74-4258-83cd-ddab84cf39c8" />


---

## 🛠️ Tech Stack

| Tool | Role |
|---|---|
| Python 3.11 | Core pipeline logic |
| scikit-learn | Gradient Boosting classifier (lead scoring model) |
| OpenAI GPT-4 | Natural language action summaries per lead |
| Streamlit | Interactive dashboard |
| Plotly | Funnel, radar, correlation, and conversion charts |
| pandas / numpy | Data manipulation |
| HubSpot API | CRM sync — contact enrichment and tier tagging |
| n8n | Workflow automation — webhook orchestration between systems |
| Asana | Sprint tracking across cross-functional workstreams |

---

## 📁 Project Structure

```
ai-lead-qualification/
├── app.py               # Streamlit dashboard (all 5 views)
├── requirements.txt     # Python dependencies
├── README.md            # Project documentation
└── .gitignore
```

> **Note:** This dashboard runs on synthetic data modeled after the real SchoolConex pipeline. No proprietary data is included.

---

## 🚀 How to Run

```bash
# 1. Clone the repo
git clone https://github.com/yourusername/ai-lead-qualification.git
cd ai-lead-qualification

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the dashboard
streamlit run app.py
```

Runs at `http://localhost:8501`

---

## 🖥️ Dashboard Views

| View | What It Shows |
|---|---|
| **Pipeline Overview** | KPI cards, weekly lead volume, conversion trend, source breakdown |
| **AI Lead Scoring** | Per-lead radar charts, behavioral signal bars, GPT-4 summaries |
| **Signal Analysis** | Feature importance, score distribution, correlation matrix, LTV scatter |
| **Conversion Impact** | Before/after comparison, hours saved, A/B test results |
| **Funnel Analytics** | Step-by-step funnel, drop-off analysis, conversion by source |

---

## 🔄 How the Pipeline Works

```
Inbound Lead
     │
     ▼
Behavioral Signal Collection (8 signals via HubSpot tracking)
     │
     ▼
scikit-learn Gradient Boosting Classifier
  → Score: 0–100
  → Tier: Hot / Warm / Cold
     │
     ▼
GPT-4 Action Summary
  → "High-intent prospect. Recommend SDR outreach within 48h."
     │
     ▼
n8n Webhook → HubSpot Contact Update
  → Tag tier, score, recommended action
  → Trigger appropriate nurture sequence
```

---

## 📌 Connection to Professional Work

- **SchoolConex (Sep–Dec 2025):** This project is a direct simulation of the AI workflow I built as a Growth & Product Intern — GPT-4 + Python automation, 10+ hours/week saved, 40% conversion improvement.
- **Asana coordination:** Managed 3+ cross-functional workstreams across product, marketing, and ops during deployment.
- **A/B testing discipline:** Validated model improvements using statistical significance testing before rolling out to the full lead pool.

---

## 📬 Let's Connect

- [LinkedIn](https://linkedin.com/in/mahindudhiya)
- [GitHub](https://github.com/yourusername)
