import streamlit as st


def glass_card(title, content, icon="", color="#00C853"):
    st.markdown(f"""
    <div class="glass-card" style="margin-bottom: 16px;">
        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 8px;">
            {f'<span style="font-size: 1.5rem;">{icon}</span>' if icon else ''}
            <h3 style="margin: 0; color: {color};">{title}</h3>
        </div>
        <div style="color: #E2E8F0;">{content}</div>
    </div>
    """, unsafe_allow_html=True)


def kpi_card(icon, value, label, color="#00C853", sub=""):
    st.markdown(f"""
    <div class="glass-card" style="text-align: center;">
        <div style="font-size: 2rem;">{icon}</div>
        <div style="font-size: 1.8rem; font-weight: 800; color: {color};">{value}</div>
        <div style="color: #94A3B8; font-size: 0.85rem;">{label}</div>
        {f'<div style="color: #64748B; font-size: 0.8rem;">{sub}</div>' if sub else ''}
    </div>
    """, unsafe_allow_html=True)


def result_card(title, items_dict):
    items = "".join(
        f'<div style="display: flex; justify-content: space-between; padding: 8px 0; '
        f'border-bottom: 1px solid rgba(255,255,255,0.05);">'
        f'<span style="color: #94A3B8;">{k}</span>'
        f'<span style="color: #E2E8F0; font-weight: 600;">{v}</span></div>'
        for k, v in items_dict.items()
    )
    st.markdown(f"""
    <div class="glass-card" style="margin: 16px 0;">
        <h3 style="margin: 0 0 12px 0; color: #00C853;">{title}</h3>
        {items}
    </div>
    """, unsafe_allow_html=True)


def prediction_card(rank, crop, confidence):
    colors = {1: "#00C853", 2: "#4FC3F7", 3: "#FFD54F"}
    badges = {1: "🥇", 2: "🥈", 3: "🥉"}
    color = colors.get(rank, "#00C853")
    badge = badges.get(rank, "")
    st.markdown(f"""
    <div class="glass-card" style="text-align: center; border-left: 4px solid {color};">
        <div style="font-size: 2rem;">{badge}</div>
        <h2 style="margin: 8px 0; color: {color};">{crop}</h2>
        <div style="font-size: 1.5rem; font-weight: 700; color: {color};">{confidence}%</div>
        <div style="color: #94A3B8; font-size: 0.85rem;">Confidence Score</div>
    </div>
    """, unsafe_allow_html=True)


def risk_card(title, level, score, details=None):
    colors = {"Low": "#00C853", "Moderate": "#FFD54F", "High": "#FF5252", "Unknown": "#94A3B8"}
    icons = {"Low": "🟢", "Moderate": "🟠", "High": "🔴", "Unknown": "⚪"}
    color = colors.get(level, "#94A3B8")
    icon = icons.get(level, "⚪")

    html = f"""
    <div class="glass-card" style="text-align: center; border: 2px solid {color};">
        <div style="font-size: 2.5rem;">{icon}</div>
        <div style="font-size: 1.5rem; font-weight: 800; color: {color};">{level}</div>
        <div style="color: #94A3B8; font-size: 0.85rem;">{title}</div>
        <div style="color: #64748B; font-size: 0.8rem;">Score: {score}/10</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def nutrient_card(nutrient, value, status):
    if status == "Optimal":
        scolor, sicon = "#00C853", "✅"
    elif status == "Deficient":
        scolor, sicon = "#FFD54F", "⚠️"
    else:
        scolor, sicon = "#4FC3F7", "📈"

    st.markdown(f"""
    <div class="glass-card" style="text-align: center;">
        <div style="font-size: 1.5rem;">{sicon}</div>
        <div style="font-weight: 700; color: #E2E8F0;">{nutrient[:4]}</div>
        <div style="font-size: 1.3rem; font-weight: 700; color: {scolor};">{value}</div>
        <div style="color: {scolor}; font-size: 0.85rem;">{status}</div>
    </div>
    """, unsafe_allow_html=True)


def disease_card(disease, confidence, risk_level):
    colors = {"High": "#FF5252", "Moderate": "#FFD54F", "Low": "#00C853", "Healthy": "#00C853"}
    icons = {"High": "🚨", "Moderate": "⚠️", "Low": "✅", "Healthy": "✅"}
    color = colors.get(risk_level, "#94A3B8")
    icon = icons.get(risk_level, "❓")
    st.markdown(f"""
    <div class="glass-card" style="text-align: center; border: 2px solid {color};">
        <div style="font-size: 2.5rem;">{icon}</div>
        <div style="font-size: 1.3rem; font-weight: 800; color: {color};">{disease}</div>
        <div style="color: #94A3B8; font-size: 0.85rem;">Confidence: {confidence}%</div>
        <div style="color: {color}; font-size: 0.85rem;">Risk: {risk_level}</div>
    </div>
    """, unsafe_allow_html=True)


def weather_class_card(icon, value, label, category):
    st.markdown(f"""
    <div class="glass-card" style="text-align: center;">
        <div style="font-size: 1.5rem;">{icon}</div>
        <div style="font-size: 1.3rem; font-weight: 700;">{value}</div>
        <div style="color: #4FC3F7; font-size: 0.85rem;">{category}</div>
        <div style="color: #64748B; font-size: 0.75rem;">{label}</div>
    </div>
    """, unsafe_allow_html=True)


def section_header(title, subtitle=""):
    st.markdown(f"""
    <div class="glass-card" style="margin-bottom: 24px;">
        <div style="display: flex; align-items: center; gap: 12px;">
            <div>
                <h1 style="margin: 0; font-size: 2rem !important;">{title}</h1>
                {f'<p style="margin: 4px 0 0 0; color: #94A3B8;">{subtitle}</p>' if subtitle else ''}
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
