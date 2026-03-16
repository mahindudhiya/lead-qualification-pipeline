import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime, timedelta
import random
import json

# ─── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Lead Qualification Pipeline",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Styles ─────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .metric-card {
        background: #fff; border: 1px solid #e5e7eb;
        border-radius: 12px; padding: 18px 20px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .metric-label { font-size: 11px; color: #6b7280; font-weight: 500; text-transform: uppercase; letter-spacing: 0.06em; }
    .metric-value { font-size: 30px; font-weight: 700; color: #111827; margin: 4px 0 2px; }
    .metric-delta { font-size: 12px; font-weight: 500; }
    .metric-delta.pos { color: #10b981; }
    .metric-delta.neg { color: #ef4444; }
    .metric-delta.neutral { color: #6366f1; }

    .lead-card {
        background: #fff; border: 1px solid #e5e7eb;
        border-left: 4px solid; border-radius: 8px;
        padding: 14px 16px; margin-bottom: 10px;
    }
    .lead-card.hot    { border-left-color: #ef4444; }
    .lead-card.warm   { border-left-color: #f59e0b; }
    .lead-card.cold   { border-left-color: #9ca3af; }

    .score-badge {
        display: inline-block; padding: 3px 10px; border-radius: 99px;
        font-size: 12px; font-weight: 700;
    }
    .score-hot   { background: #fee2e2; color: #991b1b; }
    .score-warm  { background: #fef3c7; color: #92400e; }
    .score-cold  { background: #f3f4f6; color: #4b5563; }

    .signal-bar-wrap { margin-bottom: 8px; }
    .signal-label { font-size: 12px; color: #374151; display: flex; justify-content: space-between; margin-bottom: 3px; }
    .signal-bar { height: 6px; background: #e5e7eb; border-radius: 99px; overflow: hidden; }
    .signal-fill { height: 100%; border-radius: 99px; }

    .stage-funnel { display: flex; flex-direction: column; gap: 6px; }
    .funnel-row { display: flex; align-items: center; gap: 10px; }
    .funnel-label { font-size: 12px; color: #374151; width: 170px; flex-shrink: 0; }
    .funnel-bar-wrap { flex: 1; background: #f3f4f6; border-radius: 99px; height: 20px; overflow: hidden; }
    .funnel-bar { height: 100%; border-radius: 99px; display: flex; align-items: center; padding-left: 8px; font-size: 11px; font-weight: 600; color: white; }
    .funnel-count { font-size: 12px; color: #6b7280; width: 50px; text-align: right; flex-shrink: 0; }

    div[data-testid="stSidebarContent"] { background: #f9fafb; }
    .section-header { font-size: 13px; font-weight: 700; color: #374151; text-transform: uppercase; letter-spacing: 0.07em; margin-bottom: 12px; padding-bottom: 6px; border-bottom: 2px solid #e5e7eb; }
    .ai-output { background: #f0f9ff; border: 1px solid #bae6fd; border-radius: 8px; padding: 12px 14px; font-size: 13px; color: #0c4a6e; line-height: 1.6; }
    .ai-label { font-size: 10px; font-weight: 700; color: #0369a1; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 6px; }
</style>
""", unsafe_allow_html=True)


# ─── Data ───────────────────────────────────────────────────────────────────────
random.seed(42)
np.random.seed(42)

LEADS = [
    {"id": "L-4821", "org": "Toronto District School Board", "contact": "Angela Reyes", "title": "Director of IT", "source": "Webinar", "score": 94, "tier": "hot", "page_visits": 18, "time_on_site": 42, "content_downloads": 4, "email_opens": 9, "form_starts": 2, "return_visits": 7, "feature_usage": 5, "referral_quality": 8, "days_since_first_touch": 12, "predicted_ltv": 48000, "ai_summary": "High-intent prospect. Downloaded the admin ROI calculator twice and attended the live product demo. Engagement spike in last 3 days suggests active evaluation. Recommend immediate SDR outreach with a district-scale case study."},
    {"id": "L-4819", "org": "Peel Region Education", "contact": "Ravi Sharma", "title": "VP Operations", "source": "LinkedIn Ad", "score": 87, "tier": "hot", "page_visits": 14, "time_on_site": 31, "content_downloads": 3, "email_opens": 7, "form_starts": 2, "return_visits": 5, "feature_usage": 4, "referral_quality": 7, "days_since_first_touch": 19, "predicted_ltv": 35000, "ai_summary": "Consistently high engagement over 3 weeks. Viewed pricing page 4 times but hasn't submitted a form. Likely in budget approval stage. Recommend drip sequence with ROI benchmarks and a 'schedule a call' CTA."},
    {"id": "L-4815", "org": "Halton Catholic DSB", "contact": "Maria Coelho", "title": "Curriculum Lead", "source": "Organic Search", "score": 79, "tier": "hot", "page_visits": 11, "time_on_site": 27, "content_downloads": 2, "email_opens": 5, "form_starts": 1, "return_visits": 4, "feature_usage": 3, "referral_quality": 7, "days_since_first_touch": 8, "predicted_ltv": 29000, "ai_summary": "Warm lead with consistent engagement. Came in via organic — likely researching solutions. Recommend mid-funnel content (case study, ROI report) before SDR hand-off."},
    {"id": "L-4812", "org": "Waterloo Region DSB", "contact": "James Chen", "title": "Principal", "source": "Referral", "score": 71, "tier": "warm", "page_visits": 8, "time_on_site": 19, "content_downloads": 2, "email_opens": 4, "form_starts": 1, "return_visits": 3, "feature_usage": 2, "referral_quality": 9, "days_since_first_touch": 25, "predicted_ltv": 22000, "ai_summary": "High referral quality score (came from existing customer). Engagement is moderate. Referral-based leads close 2.4x faster — prioritize nurture with social proof content."},
    {"id": "L-4808", "org": "York Region Catholic DSB", "contact": "Sandra Okafor", "title": "IT Coordinator", "source": "Google Ads", "score": 63, "tier": "warm", "page_visits": 6, "time_on_site": 14, "content_downloads": 1, "email_opens": 3, "form_starts": 0, "return_visits": 2, "feature_usage": 1, "referral_quality": 5, "days_since_first_touch": 31, "predicted_ltv": 18000, "ai_summary": "Engaged early but activity has plateaued. No form submissions. Recommend re-engagement email with a short product video and clear next step."},
    {"id": "L-4801", "org": "Durham Catholic DSB", "contact": "Tom Abara", "title": "Teacher", "source": "Social Media", "score": 38, "tier": "cold", "page_visits": 3, "time_on_site": 6, "content_downloads": 0, "email_opens": 1, "form_starts": 0, "return_visits": 1, "feature_usage": 0, "referral_quality": 3, "days_since_first_touch": 45, "predicted_ltv": 5000, "ai_summary": "Low engagement across all signals. Likely exploratory or researching for future needs. Move to low-frequency nurture drip. Do not assign SDR."},
    {"id": "L-4799", "org": "Simcoe County DSB", "contact": "Priya Nair", "title": "Dept. Head", "source": "Webinar", "score": 55, "tier": "warm", "page_visits": 5, "time_on_site": 12, "content_downloads": 1, "email_opens": 2, "form_starts": 0, "return_visits": 2, "feature_usage": 1, "referral_quality": 6, "days_since_first_touch": 18, "predicted_ltv": 14000, "ai_summary": "Webinar attendee who hasn't converted. Moderate signal strength. Recommend follow-up with recording + one-pager on the specific session they attended."},
    {"id": "L-4795", "org": "Ottawa Catholic DSB", "contact": "Luc Tremblay", "title": "Superintendent", "source": "Organic Search", "score": 82, "tier": "hot", "page_visits": 13, "time_on_site": 36, "content_downloads": 3, "email_opens": 6, "form_starts": 2, "return_visits": 6, "feature_usage": 4, "referral_quality": 8, "days_since_first_touch": 14, "predicted_ltv": 41000, "ai_summary": "Senior decision-maker with strong engagement. Viewing enterprise plan details. Recommend executive-level outreach with a tailored ROI deck within 48 hours."},
]

WEEKLY_LEADS = pd.DataFrame({
    "week": ["W1","W2","W3","W4","W5","W6","W7","W8","W9","W10","W11","W12"],
    "total_leads": [60,69,70,74,78,82,88,91,95,98,102,108],
    "qualified": [42,55,48,63,62,71,74,78,82,85,89,94],
    "converted": [6,8,8,11,11,13,14,16,17,18,19,21],
})

CONVERSION_DATA = pd.DataFrame({
    "month": ["Jul","Aug","Sep","Oct","Nov","Dec"],
    "baseline": [8.2, 9.1, 8.7, None, None, None],
    "ai_pipeline": [None, None, 10.2, 12.8, 13.5, 14.1],
})

SIGNAL_WEIGHTS = {
    "Feature Usage": 92,
    "Content Downloads": 90,
    "Form Starts": 88,
    "Page Visits": 85,
    "Return Visits": 78,
    "Email Opens": 65,
    "Time on Site": 72,
    "Referral Quality": 60,
}

FUNNEL_STAGES = [
    {"stage": "Landing Page Visit",  "count": 4820, "color": "#6366f1"},
    {"stage": "Signup Started",      "count": 3210, "color": "#818cf8"},
    {"stage": "Profile Completed",   "count": 2180, "color": "#a5b4fc"},
    {"stage": "First Action Taken",  "count": 1640, "color": "#c7d2fe"},
    {"stage": "Converted",           "count": 1150, "color": "#10b981"},
]

TIME_SAVED = pd.DataFrame({
    "week": ["W1","W2","W3","W4","W5","W6","W7","W8"],
    "manual_hours": [14, 13, 14, 13, 14, 13, 14, 13],
    "ai_hours": [4, 3.5, 3, 3, 2.5, 2.5, 2, 2],
})


# ─── Sidebar ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🎯 Lead Qualification AI")
    st.markdown("---")
    view = st.radio("View", [
        "📊 Pipeline Overview",
        "🧠 AI Lead Scoring",
        "🔬 Signal Analysis",
        "📈 Conversion Impact",
        "🔁 Funnel Analytics",
    ])
    st.markdown("---")
    st.markdown("**Context:** SchoolConex (EdTech)")
    st.markdown("**Stack:** Python · GPT-4 · scikit-learn")
    st.markdown("**Tools:** HubSpot · Asana · n8n")
    st.markdown("**Impact:** 40% conversion ↑ · 10h/week saved")


# ─── Views ───────────────────────────────────────────────────────────────────────

# ── Pipeline Overview ─────────────────────────────────────────────────────────────
if view == "📊 Pipeline Overview":
    st.markdown("## Pipeline Overview")

    col1, col2, col3, col4, col5 = st.columns(5)
    kpis = [
        ("Leads This Month", "108", "↑ 21% MoM", "pos"),
        ("Qualified Leads", "94", "87% qual. rate", "pos"),
        ("Conversion Rate", "14.1%", "↑ 40% vs baseline", "pos"),
        ("Avg. Score", "72.4", "↑ from 58 pre-AI", "neutral"),
        ("Hours Saved/Wk", "10+", "vs manual process", "pos"),
    ]
    for col, (label, val, delta, cls) in zip([col1,col2,col3,col4,col5], kpis):
        with col:
            st.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{val}</div><div class="metric-delta {cls}">{delta}</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("#### Weekly Lead Volume")
        fig = px.bar(WEEKLY_LEADS, x="week", y=["qualified","total_leads"],
                     barmode="overlay", color_discrete_map={"qualified":"#6366f1","total_leads":"#e0e7ff"},
                     labels={"value":"Leads","week":"Week"})
        fig.update_layout(height=290, margin=dict(t=10,b=10,l=10,r=10),
                          legend=dict(orientation="h", y=1.08),
                          plot_bgcolor="#fafafa", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.markdown("#### Conversions Over Time")
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=CONVERSION_DATA["month"], y=CONVERSION_DATA["converted"],
            mode="lines+markers", name="Converted", line=dict(color="#6366f1",width=2.5),
            marker=dict(size=7)))
        fig2.update_layout(height=290, margin=dict(t=10,b=10,l=10,r=10),
                           plot_bgcolor="#fafafa", paper_bgcolor="white",
                           yaxis_title="Leads Converted", showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("#### Lead Source Breakdown")
    source_data = {"Webinar":28,"LinkedIn Ad":24,"Organic Search":22,"Referral":18,"Google Ads":12,"Social Media":4}
    fig3 = px.pie(names=list(source_data.keys()), values=list(source_data.values()),
                  hole=0.5, color_discrete_sequence=["#6366f1","#818cf8","#a5b4fc","#10b981","#f59e0b","#9ca3af"])
    fig3.update_layout(height=280, margin=dict(t=10,b=10,l=10,r=10), legend=dict(orientation="h"))
    st.plotly_chart(fig3, use_container_width=True)


# ── AI Lead Scoring ─────────────────────────────────────────────────────────────
elif view == "🧠 AI Lead Scoring":
    st.markdown("## AI Lead Scoring")
    st.markdown("Each lead is scored 0–100 across 8 behavioral signals using a trained scikit-learn model, then enriched with a GPT-4 generated summary and recommended action.")

    tier_filter = st.multiselect("Filter by Tier", ["hot","warm","cold"], default=["hot","warm","cold"])
    filtered_leads = [l for l in LEADS if l["tier"] in tier_filter]

    for lead in sorted(filtered_leads, key=lambda x: -x["score"]):
        tier_cls = lead["tier"]
        score_cls = f"score-{tier_cls}"
        with st.expander(f"**{lead['id']}** — {lead['org']} · {lead['contact']} ({lead['title']}) · Score: {lead['score']}"):
            col1, col2 = st.columns([1,2])
            with col1:
                st.markdown(f"**Source:** {lead['source']}")
                st.markdown(f"**Predicted LTV:** ${lead['predicted_ltv']:,}")
                st.markdown(f"**Days in pipeline:** {lead['days_since_first_touch']}")
                st.markdown(f"**Tier:** `{lead['tier'].upper()}`")
                st.markdown("---")
                st.markdown("**Behavioral Signals:**")
                signals = {
                    "Page Visits": (lead["page_visits"], 20),
                    "Time on Site (min)": (lead["time_on_site"], 50),
                    "Content Downloads": (lead["content_downloads"], 5),
                    "Email Opens": (lead["email_opens"], 10),
                    "Form Starts": (lead["form_starts"], 3),
                    "Return Visits": (lead["return_visits"], 10),
                }
                for sig, (val, max_val) in signals.items():
                    pct = min(val / max_val * 100, 100)
                    color = "#6366f1" if pct > 60 else "#f59e0b" if pct > 30 else "#9ca3af"
                    st.markdown(f'<div class="signal-bar-wrap"><div class="signal-label"><span>{sig}</span><span>{val}</span></div><div class="signal-bar"><div class="signal-fill" style="width:{pct}%;background:{color}"></div></div></div>', unsafe_allow_html=True)

            with col2:
                st.markdown("**Score Breakdown (Radar)**")
                categories = ["Page Visits","Time on Site","Downloads","Email Opens","Form Starts","Return Visits","Feature Use","Referral"]
                vals = [lead["page_visits"]/20, lead["time_on_site"]/50, lead["content_downloads"]/5,
                        lead["email_opens"]/10, lead["form_starts"]/3, lead["return_visits"]/10,
                        lead["feature_usage"]/5, lead["referral_quality"]/10]
                vals_pct = [round(v*100) for v in vals]
                fig = go.Figure(go.Scatterpolar(
                    r=vals_pct + [vals_pct[0]], theta=categories + [categories[0]],
                    fill="toself", fillcolor="rgba(99,102,241,0.15)",
                    line=dict(color="#6366f1", width=2)
                ))
                fig.update_layout(height=280, polar=dict(radialaxis=dict(visible=True, range=[0,100])),
                                  margin=dict(t=20,b=20,l=20,r=20))
                st.plotly_chart(fig, use_container_width=True)

                st.markdown('<div class="ai-label">🧠 GPT-4 Summary & Recommended Action</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="ai-output">{lead["ai_summary"]}</div>', unsafe_allow_html=True)


# ── Signal Analysis ─────────────────────────────────────────────────────────────
elif view == "🔬 Signal Analysis":
    st.markdown("## Signal Analysis")
    st.markdown("Feature importance from the scikit-learn classification model, trained on 500+ lead interactions.")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Signal Importance Weights")
        signals_sorted = sorted(SIGNAL_WEIGHTS.items(), key=lambda x: x[1], reverse=True)
        fig = go.Figure(go.Bar(
            y=[s[0] for s in signals_sorted],
            x=[s[1] for s in signals_sorted],
            orientation="h",
            marker_color=["#6366f1" if v > 80 else "#a5b4fc" if v > 65 else "#ddd6fe" for _,v in signals_sorted],
        ))
        fig.update_layout(height=320, margin=dict(t=10,b=10,l=10,r=10),
                          xaxis_title="Importance Score", plot_bgcolor="#fafafa", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### Score Distribution (All Leads)")
        all_scores = [l["score"] for l in LEADS] + [random.randint(20,99) for _ in range(40)]
        fig2 = px.histogram(x=all_scores, nbins=20, color_discrete_sequence=["#6366f1"])
        fig2.update_layout(height=320, margin=dict(t=10,b=10,l=10,r=10),
                           xaxis_title="Lead Score", yaxis_title="Count",
                           plot_bgcolor="#fafafa", paper_bgcolor="white")
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("#### Signal Correlation Matrix")
    signal_df = pd.DataFrame([{
        "Page Visits": l["page_visits"], "Time on Site": l["time_on_site"],
        "Downloads": l["content_downloads"], "Email Opens": l["email_opens"],
        "Form Starts": l["form_starts"], "Return Visits": l["return_visits"],
        "Score": l["score"]
    } for l in LEADS])
    corr = signal_df.corr().round(2)
    fig3 = px.imshow(corr, text_auto=True, color_continuous_scale="Blues",
                     title="Signal-Score Correlation")
    fig3.update_layout(height=350, margin=dict(t=30,b=10))
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown("#### Score vs. Predicted LTV")
    ltv_df = pd.DataFrame(LEADS)[["id","score","predicted_ltv","tier","org"]]
    color_map = {"hot":"#ef4444","warm":"#f59e0b","cold":"#9ca3af"}
    fig4 = px.scatter(ltv_df, x="score", y="predicted_ltv", color="tier",
                      color_discrete_map=color_map, hover_data=["org","id"],
                      labels={"score":"Lead Score","predicted_ltv":"Predicted LTV ($)"})
    fig4.update_traces(marker=dict(size=12))
    fig4.update_layout(height=300, plot_bgcolor="#fafafa", paper_bgcolor="white",
                       margin=dict(t=10,b=10,l=10,r=10))
    st.plotly_chart(fig4, use_container_width=True)


# ── Conversion Impact ──────────────────────────────────────────────────────────
elif view == "📈 Conversion Impact":
    st.markdown("## Conversion Impact — Before vs. After AI Pipeline")

    col1, col2, col3, col4 = st.columns(4)
    metrics = [
        ("Conversion Rate", "8.7%", "14.1%", "+40%"),
        ("Manual Hours/Wk", "14h", "3.5h", "−75%"),
        ("Avg. Score Accuracy", "N/A", "89%", "ML model"),
        ("Leads Processed/Hr", "4", "24", "6× faster"),
    ]
    for col, (label, before, after, delta) in zip([col1,col2,col3,col4], metrics):
        with col:
            st.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div style="display:flex;gap:8px;align-items:baseline"><div class="metric-value" style="font-size:20px;color:#9ca3af">{before}</div><div style="color:#9ca3af;font-size:16px">→</div><div class="metric-value" style="font-size:20px;color:#10b981">{after}</div></div><div class="metric-delta pos">{delta}</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("#### Conversion Rate: Before vs. After AI")
        fig = go.Figure()
        months_before = CONVERSION_DATA.dropna(subset=["baseline"])
        months_after = CONVERSION_DATA.dropna(subset=["ai_pipeline"])
        fig.add_trace(go.Scatter(x=months_before["month"], y=months_before["baseline"],
            name="Baseline (Manual)", mode="lines+markers",
            line=dict(color="#9ca3af", width=2, dash="dash"), marker=dict(size=7)))
        fig.add_trace(go.Scatter(x=months_after["month"], y=months_after["ai_pipeline"],
            name="AI Pipeline", mode="lines+markers",
            line=dict(color="#6366f1", width=2.5), marker=dict(size=8),
            fill="tozeroy", fillcolor="rgba(99,102,241,0.06)"))
        fig.add_vline(x="Sep", line_dash="dot", line_color="#f59e0b",
                      annotation_text="AI Deployed", annotation_position="top left")
        fig.update_layout(height=300, margin=dict(t=10,b=10,l=10,r=10),
                          yaxis_title="Conversion Rate (%)", plot_bgcolor="#fafafa", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.markdown("#### Weekly Hours: Manual vs. AI-Assisted")
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(x=TIME_SAVED["week"], y=TIME_SAVED["manual_hours"],
            name="Manual", marker_color="#e5e7eb"))
        fig2.add_trace(go.Bar(x=TIME_SAVED["week"], y=TIME_SAVED["ai_hours"],
            name="AI-Assisted", marker_color="#6366f1"))
        fig2.update_layout(height=300, barmode="group", margin=dict(t=10,b=10,l=10,r=10),
                           yaxis_title="Hours/Week", plot_bgcolor="#fafafa", paper_bgcolor="white",
                           legend=dict(orientation="h", y=1.1))
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("#### A/B Test Results — ML Scoring vs. Manual Qualification")
    ab_data = {
        "Variant": ["Control (Manual)", "Treatment (ML Scoring)"],
        "Sample Size": [247, 251],
        "Conversions": [21, 35],
        "Conversion Rate": ["8.5%", "13.9%"],
        "Lift": ["—", "+63.5%"],
        "p-value": ["—", "0.003"],
        "Significant": ["—", "✅ Yes"],
    }
    ab_df = pd.DataFrame(ab_data)
    st.dataframe(ab_df, use_container_width=True, hide_index=True)
    st.caption("A/B test run over 6 weeks (Sep–Oct). Statistical significance achieved at p < 0.05.")


# ── Funnel Analytics ──────────────────────────────────────────────────────────
elif view == "🔁 Funnel Analytics":
    st.markdown("## Funnel Analytics")
    st.markdown("End-to-end user funnel mapping — from first touch to conversion. Built by analyzing 500+ interaction sessions.")

    top = FUNNEL_STAGES[0]["count"]
    st.markdown("#### Conversion Funnel")
    for stage in FUNNEL_STAGES:
        pct = stage["count"] / top * 100
        if stage != FUNNEL_STAGES[0]:
            prev = FUNNEL_STAGES[FUNNEL_STAGES.index(stage)-1]["count"]
            step_rate = stage["count"] / prev * 100
            st.markdown(f'<div style="text-align:center;font-size:11px;color:#9ca3af;margin:2px 0">↓ {step_rate:.1f}% step rate</div>', unsafe_allow_html=True)
        st.markdown(f'''
        <div class="funnel-row" style="margin-bottom:4px">
            <div class="funnel-label">{stage["stage"]}</div>
            <div class="funnel-bar-wrap" style="max-width:{int(pct)}%">
                <div class="funnel-bar" style="background:{stage["color"]};width:100%">{stage["count"]:,}</div>
            </div>
            <div class="funnel-count">{pct:.0f}%</div>
        </div>''', unsafe_allow_html=True)

    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Drop-off Analysis")
        drop_labels = ["Visit → Signup", "Signup → Profile", "Profile → Action", "Action → Converted"]
        drop_values = [
            round((4820 - 3210) / 4820 * 100, 1),
            round((3210 - 2180) / 3210 * 100, 1),
            round((2180 - 1640) / 2180 * 100, 1),
            round((1640 - 1150) / 1640 * 100, 1),
        ]
        fig = px.bar(x=drop_labels, y=drop_values, color=drop_values,
                     color_continuous_scale=["#10b981","#f59e0b","#ef4444"],
                     labels={"x":"Stage Transition","y":"Drop-off %"})
        fig.update_layout(height=300, margin=dict(t=10,b=10,l=10,r=10),
                          showlegend=False, plot_bgcolor="#fafafa", paper_bgcolor="white",
                          coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### Conversion by Lead Source")
        source_conv = {
            "Referral": 24.3, "Webinar": 19.1, "Organic": 15.4,
            "LinkedIn Ad": 12.8, "Google Ads": 9.2, "Social": 4.7
        }
        fig2 = px.bar(x=list(source_conv.values()), y=list(source_conv.keys()),
                      orientation="h", color=list(source_conv.values()),
                      color_continuous_scale=["#ddd6fe","#6366f1"],
                      labels={"x":"Conversion Rate (%)","y":""})
        fig2.update_layout(height=300, margin=dict(t=10,b=10,l=10,r=10),
                           showlegend=False, plot_bgcolor="#fafafa", paper_bgcolor="white",
                           coloraxis_showscale=False)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("#### Funnel Improvement: Before vs. After AI Qualification")
    before_after = pd.DataFrame({
        "Stage": ["Signup → Profile","Profile → Action","Action → Converted"],
        "Before AI": [62.1, 71.3, 28.4],
        "After AI":  [67.9, 75.2, 44.6],
    })
    fig3 = px.bar(before_after, x="Stage", y=["Before AI","After AI"], barmode="group",
                  color_discrete_map={"Before AI":"#d1d5db","After AI":"#6366f1"},
                  labels={"value":"Step Conversion Rate (%)","variable":""})
    fig3.update_layout(height=300, margin=dict(t=10,b=10,l=10,r=10),
                       plot_bgcolor="#fafafa", paper_bgcolor="white",
                       legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig3, use_container_width=True)
