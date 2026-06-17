import plotly.graph_objects as go
import plotly.express as px
import streamlit as st
import pandas as pd
import numpy as np


def create_gauge_chart(value, title, max_val=100, color="#00C853"):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={"text": title, "font": {"color": "#E2E8F0", "size": 14}},
        number={"font": {"color": color, "size": 28}},
        gauge={
            "axis": {"range": [0, max_val], "tickcolor": "#64748B", "tickfont": {"color": "#64748B"}},
            "bar": {"color": color},
            "bgcolor": "rgba(255,255,255,0.05)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, max_val * 0.3], "color": "rgba(255,82,82,0.2)"},
                {"range": [max_val * 0.3, max_val * 0.6], "color": "rgba(255,213,79,0.2)"},
                {"range": [max_val * 0.6, max_val], "color": "rgba(0,200,83,0.2)"},
            ],
        }
    ))
    fig.update_layout(
        height=200,
        margin=dict(l=20, r=20, t=30, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#94A3B8"},
    )
    return fig


def create_nutrient_bar_chart(nutrients):
    df = pd.DataFrame([
        {"Nutrient": k, "Value": v["value"], "Status": v["status"]}
        for k, v in nutrients.items()
    ])

    colors = {"Optimal": "#00C853", "Deficient": "#FFD54F", "Excessive": "#4FC3F7"}
    df["Color"] = df["Status"].map(colors)

    fig = go.Figure()
    for _, row in df.iterrows():
        fig.add_trace(go.Bar(
            x=[row["Nutrient"]],
            y=[row["Value"]],
            name=row["Nutrient"],
            marker_color=row["Color"],
            text=[f"{row['Value']} ({row['Status']})"],
            textposition="outside",
            textfont={"color": "#E2E8F0", "size": 11},
        ))

    fig.update_layout(
        title={"text": "Nutrient Levels", "font": {"color": "#E2E8F0"}, "x": 0.5},
        xaxis={"title": "", "tickfont": {"color": "#94A3B8"}},
        yaxis={"title": "Value (mg/kg)", "tickfont": {"color": "#64748B"}, "gridcolor": "rgba(255,255,255,0.05)"},
        height=300,
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        barmode="group",
    )
    return fig


def create_crop_suitability_chart(scores_df):
    scores_df = scores_df.copy()
    scores_df["Confidence_Num"] = scores_df["Confidence"].str.rstrip("%").astype(float)

    fig = go.Figure()
    colors = ["#00C853" if v > 80 else "#4FC3F7" if v > 60 else "#FFD54F" if v > 40 else "#FF5252"
              for v in scores_df["Confidence_Num"]]

    fig.add_trace(go.Bar(
        x=scores_df["Crop"],
        y=scores_df["Confidence_Num"],
        marker_color=colors,
        text=scores_df["Confidence"],
        textposition="outside",
        textfont={"color": "#E2E8F0", "size": 10},
    ))

    fig.update_layout(
        title={"text": "Crop Suitability Scores", "font": {"color": "#E2E8F0"}, "x": 0.5},
        xaxis={"tickfont": {"color": "#94A3B8"}, "tickangle": -45},
        yaxis={"title": "Confidence (%)", "range": [0, 105],
               "tickfont": {"color": "#64748B"}, "gridcolor": "rgba(255,255,255,0.05)"},
        height=350,
        margin=dict(l=20, r=20, t=40, b=60),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
    )
    return fig


def create_radar_chart(values_dict, title="Soil Health Radar"):
    categories = list(values_dict.keys())
    values = list(values_dict.values()) + [list(values_dict.values())[0]]

    fig = go.Figure(data=go.Scatterpolar(
        r=values,
        theta=categories + [categories[0]],
        fill="toself",
        fillcolor="rgba(0,200,83,0.2)",
        line=dict(color="#00C853", width=2),
    ))

    fig.update_layout(
        title={"text": title, "font": {"color": "#E2E8F0"}, "x": 0.5},
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], color="#64748B", gridcolor="rgba(255,255,255,0.1)"),
            bgcolor="rgba(0,0,0,0)",
        ),
        height=350,
        margin=dict(l=60, r=60, t=40, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        font={"color": "#94A3B8"},
        showlegend=False,
    )
    return fig


def create_weather_line_chart():
    import random
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    temps = [random.randint(20, 35) for _ in range(7)]
    humidity = [random.randint(40, 85) for _ in range(7)]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=days, y=temps, mode="lines+markers",
        name="Temperature (°C)",
        line=dict(color="#FF5252", width=2),
        marker=dict(size=8, color="#FF5252"),
    ))
    fig.add_trace(go.Scatter(
        x=days, y=humidity, mode="lines+markers",
        name="Humidity (%)",
        line=dict(color="#4FC3F7", width=2),
        marker=dict(size=8, color="#4FC3F7"),
        yaxis="y2",
    ))

    fig.update_layout(
        title={"text": "Weather Forecast", "font": {"color": "#E2E8F0"}, "x": 0.5},
        xaxis={"tickfont": {"color": "#94A3B8"}, "gridcolor": "rgba(255,255,255,0.05)"},
        yaxis={"title": "Temperature (°C)", "tickfont": {"color": "#64748B"}, "gridcolor": "rgba(255,255,255,0.05)"},
        yaxis2={"title": "Humidity (%)", "overlaying": "y", "side": "right",
                "tickfont": {"color": "#4FC3F7"}, "gridcolor": "rgba(255,255,255,0)"},
        height=300,
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend={"font": {"color": "#94A3B8"}},
    )
    return fig


def create_risk_pie_chart(soil_risk, weather_risk, yield_risk):
    risk_levels = {"Low": 1, "Moderate": 2, "High": 3}
    scores = {
        "Soil Risk": risk_levels.get(soil_risk, 1),
        "Weather Risk": risk_levels.get(weather_risk, 1),
        "Yield Risk": risk_levels.get(yield_risk, 1),
    }

    colors_list = ["#00C853" if v == 1 else "#FFD54F" if v == 2 else "#FF5252" for v in scores.values()]

    fig = go.Figure(data=[go.Pie(
        labels=list(scores.keys()),
        values=list(scores.values()),
        marker_colors=colors_list,
        textinfo="label+percent",
        textfont={"color": "#E2E8F0", "size": 12},
        hole=0.4,
    )])

    fig.update_layout(
        title={"text": "Risk Distribution", "font": {"color": "#E2E8F0"}, "x": 0.5},
        height=300,
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=True,
        legend={"font": {"color": "#94A3B8"}},
    )
    return fig


def create_disease_bar_chart(disease_df):
    fig = go.Figure()
    colors = ["#FF5252" if d in ["Leaf Blight", "Bacterial Spot"] else "#FFD54F" if d == "Rust Disease" else "#00C853"
              for d in disease_df["Disease"]]
    fig.add_trace(go.Bar(
        x=disease_df["Disease"],
        y=disease_df["Count"],
        marker_color=colors,
        text=disease_df["Count"],
        textposition="outside",
        textfont={"color": "#E2E8F0", "size": 11},
    ))
    fig.update_layout(
        title={"text": "Disease Prevalence in Dataset", "font": {"color": "#E2E8F0"}, "x": 0.5},
        xaxis={"tickfont": {"color": "#94A3B8"}, "tickangle": -30},
        yaxis={"title": "Sample Count", "tickfont": {"color": "#64748B"}, "gridcolor": "rgba(255,255,255,0.05)"},
        height=350,
        margin=dict(l=20, r=20, t=40, b=60),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
    )
    return fig


def display_chart(fig, use_container_width=True):
    st.plotly_chart(fig, use_container_width=use_container_width, config={"displayModeBar": False})
