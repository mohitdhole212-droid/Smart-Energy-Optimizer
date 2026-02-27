"""
Enhanced Streamlit Dashboard for AI Energy Optimizer
------------------------------------------------------
Professional UI with advanced visualizations and user-friendly inputs
Perfect for college mini project demonstration
"""

import os
import json
import requests
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time
from simple_email import send_simple_email

# ========================
# CONFIGURATION
# ========================
BACKEND_BASE_URL = os.getenv("BACKEND_BASE_URL", "http://localhost:8000")

APPLIANCE_ICONS = {
    "Air Conditioning": "❄️",
    "Washing Machine": "🧺",
    "Dishwasher": "🍽️",
    "Microwave": "🔥",
    "Computer": "💻",
    "Refrigerator": "🧊",
    "Oven": "🍕",
    "Heater": "🌡️",
    "TV": "📺",
    "Lights": "💡"
}

TIMEZONES = ["Asia/Kolkata", "UTC", "Europe/London", "America/New_York", "Asia/Singapore"]

# ========================
# PAGE CONFIG
# ========================
st.set_page_config(
    page_title="AI Energy Optimizer",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ========================
# CUSTOM CSS
# ========================
st.markdown("""
<style>
    /* Main theme */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Card styling */
    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin: 10px 0;
    }
    
    /* Header styling */
    .dashboard-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 30px;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 8px 16px rgba(0,0,0,0.2);
    }
    
    /* Button styling */
    .stButton>button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 12px 30px;
        border-radius: 25px;
        font-weight: 600;
        transition: all 0.3s;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.2);
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: #f8f9fa;
    }
    
    /* Recommendation cards */
    .recommendation-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 20px;
        border-radius: 12px;
        margin: 10px 0;
        border-left: 5px solid #667eea;
    }
    
    /* Success message */
    .success-banner {
        background: linear-gradient(90deg, #11998e 0%, #38ef7d 100%);
        color: white;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
        font-weight: 600;
        margin: 20px 0;
    }
</style>
""", unsafe_allow_html=True)

# ========================
# HELPER FUNCTIONS
# ========================

def create_gauge_chart(value, title, max_value=None, color="#667eea"):
    """Create a professional gauge chart"""
    if max_value is None:
        max_value = value * 2 if value > 0 else 100
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': title, 'font': {'size': 20, 'color': '#2c3e50'}},
        delta={'reference': max_value * 0.5},
        gauge={
            'axis': {'range': [None, max_value], 'tickwidth': 1, 'tickcolor': "darkblue"},
            'bar': {'color': color},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, max_value * 0.33], 'color': '#e8f5e9'},
                {'range': [max_value * 0.33, max_value * 0.66], 'color': '#fff9c4'},
                {'range': [max_value * 0.66, max_value], 'color': '#ffebee'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': max_value * 0.9
            }
        }
    ))
    
    fig.update_layout(
        height=250,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        font={'color': "#2c3e50", 'family': "Arial"}
    )
    
    return fig

def create_savings_bar_chart(actions):
    """Create bar chart for savings by appliance"""
    if not actions:
        return None
    
    appliances = [a.get('appliance', 'Unknown') for a in actions]
    kwh_savings = [a.get('estimated_kwh_saving', 0) or a.get('expected_kwh_saving', 0) for a in actions]
    cost_savings = [a.get('estimated_cost_saving', 0) or a.get('expected_cost_saving', 0) for a in actions]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='kWh Savings',
        x=appliances,
        y=kwh_savings,
        marker_color='#667eea',
        text=[f'{v:.2f}' for v in kwh_savings],
        textposition='auto',
    ))
    
    fig.add_trace(go.Bar(
        name='Cost Savings (₹)',
        x=appliances,
        y=cost_savings,
        marker_color='#764ba2',
        text=[f'₹{v:.2f}' for v in cost_savings],
        textposition='auto',
    ))
    
    fig.update_layout(
        title='Savings Breakdown by Appliance',
        xaxis_title='Appliance',
        yaxis_title='Savings',
        barmode='group',
        height=400,
        template='plotly_white',
        font=dict(size=12)
    )
    
    return fig

def post_optimize_energy(payload):
    """Call backend API"""
    url = f"{BACKEND_BASE_URL}/optimize-energy"
    resp = requests.post(url, json=payload, timeout=60)
    resp.raise_for_status()
    return resp.json()

def post_email_plan(plan, email, name):
    """Send plan via email"""
    url = f"{BACKEND_BASE_URL}/email-plan"
    payload = {"plan_json": plan, "email": email, "name": name}
    resp = requests.post(url, json=payload, timeout=60)
    resp.raise_for_status()
    return resp.json()

# ========================
# MAIN APP
# ========================

# Header
st.markdown("""
<div class="dashboard-header">
    <h1>⚡ AI Energy Optimizer Dashboard</h1>
    <p style="font-size: 18px; margin-top: 10px;">
        Smart Home Energy Management powered by Agentic AI
    </p>
    <p style="font-size: 14px; opacity: 0.9;">
        Predict • Optimize • Save Energy & Money
    </p>
</div>
""", unsafe_allow_html=True)

# Initialize session state
if "plan" not in st.session_state:
    st.session_state.plan = None
if "history" not in st.session_state:
    st.session_state.history = []

# ========================
# SIDEBAR - INPUT PARAMETERS
# ========================
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/000000/energy.png", width=80)
    st.title("⚙️ Configuration")
    
    st.markdown("---")
    st.subheader("🏠 Household Info")
    hh_size = st.slider("Number of people", 1, 10, 4)
    
    st.markdown("---")
    st.subheader("🔌 Appliances")
    st.caption("Select appliances in your home:")
    
    appliances = []
    col1, col2 = st.columns(2)
    
    with col1:
        if st.checkbox("❄️ AC", value=True):
            appliances.append("Air Conditioning")
        if st.checkbox("🧺 Washer", value=True):
            appliances.append("Washing Machine")
        if st.checkbox("🍽️ Dishwasher", value=True):
            appliances.append("Dishwasher")
        if st.checkbox("🔥 Microwave", value=False):
            appliances.append("Microwave")
        if st.checkbox("🌡️ Heater", value=True):
            appliances.append("Heater")
    
    with col2:
        if st.checkbox("💻 Computer", value=True):
            appliances.append("Computer")
        if st.checkbox("🧊 Fridge", value=False):
            appliances.append("Refrigerator")
        if st.checkbox("🍕 Oven", value=False):
            appliances.append("Oven")
        if st.checkbox("📺 TV", value=False):
            appliances.append("TV")
        if st.checkbox("💡 Lights", value=False):
            appliances.append("Lights")
    
    st.markdown("---")
    st.subheader("📍 Location")
    city = st.text_input("City", value="Pune, India")
    timezone = st.selectbox("Timezone", TIMEZONES, index=0)
    
    st.markdown("---")
    st.subheader("💰 Electricity Tariff")
    rate_peak = st.number_input("Peak rate (₹/kWh)", 0.0, 50.0, 12.0, 0.5)
    rate_offpeak = st.number_input("Off-peak rate (₹/kWh)", 0.0, 50.0, 7.5, 0.5)
    
    col1, col2 = st.columns(2)
    with col1:
        peak_start = st.time_input("Peak start", datetime.now().replace(hour=18, minute=0).time())
    with col2:
        peak_end = st.time_input("Peak end", datetime.now().replace(hour=22, minute=0).time())
    
    st.markdown("---")
    st.subheader("📧 Email Notification")
    email = st.text_input("Your email (optional)")
    name = st.text_input("Your name", value="User")

# ========================
# MAIN CONTENT
# ========================

# Action buttons
col1, col2, col3 = st.columns([2, 2, 1])

with col1:
    if st.button("🚀 Generate Optimization Plan", use_container_width=True):
        if not appliances:
            st.error("⚠️ Please select at least one appliance!")
        else:
            with st.spinner("🔄 Analyzing your energy usage..."):
                try:
                    # Prepare request
                    payload = {
                        "hh_size": hh_size,
                        "appliances_present": appliances,
                        "latitude": 18.6298,  # Default, will be geocoded
                        "longitude": 73.7997,
                        "timezone": timezone,
                        "rate_peak": rate_peak,
                        "rate_offpeak": rate_offpeak,
                        "tariff_peak_start": peak_start.strftime("%H:%M"),
                        "tariff_peak_end": peak_end.strftime("%H:%M")
                    }
                    
                    # Call API
                    plan = post_optimize_energy(payload)
                    st.session_state.plan = plan
                    
                    # Add to history
                    st.session_state.history.append({
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "plan": plan
                    })
                    
                    st.markdown('<div class="success-banner">✅ Optimization Complete!</div>', unsafe_allow_html=True)
                    time.sleep(0.5)
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")

with col2:
    if st.button("📧 Send via Email", use_container_width=True):
        if not st.session_state.plan:
            st.warning("⚠️ Generate a plan first!")
        elif not email:
            st.warning("⚠️ Please enter your email address!")
        else:
            with st.spinner("📤 Sending email..."):
                try:
                    result = send_simple_email(st.session_state.plan, email, name)
                    if result["status"] == "success":
                        st.success(f"✅ {result['message']}")
                    else:
                        st.error(f"❌ {result['message']}")
                except Exception as e:
                    st.error(f"❌ Email error: {str(e)}")

with col3:
    if st.button("🔄 Reset", use_container_width=True):
        st.session_state.plan = None
        st.rerun()

# ========================
# DISPLAY RESULTS
# ========================

if st.session_state.plan:
    plan = st.session_state.plan
    
    # Extract data
    weather = plan.get("weather", {})
    actions = plan.get("plan", {}).get("actions", []) or plan.get("actions", [])
    summary = plan.get("plan", {}).get("summary", "") or plan.get("summary", "")
    
    # Calculate totals
    total_kwh = sum(a.get("estimated_kwh_saving", 0) or a.get("expected_kwh_saving", 0) for a in actions)
    total_cost = sum(a.get("estimated_cost_saving", 0) or a.get("expected_cost_saving", 0) for a in actions)
    
    # Weather Section
    if weather:
        st.markdown("### 🌤️ Tomorrow's Weather Forecast")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("🌡️ High", f"{weather.get('temp_high', 'N/A')}°C")
        with col2:
            st.metric("🌡️ Low", f"{weather.get('temp_low', 'N/A')}°C")
        with col3:
            st.metric("☁️ Condition", weather.get('condition', 'N/A'))
        with col4:
            st.metric("📅 Date", weather.get('date', 'N/A'))
    
    st.markdown("---")
    
    # Summary
    if summary:
        st.markdown("### 📊 Analysis Summary")
        st.info(summary)
    
    st.markdown("---")
    
    # Savings Overview
    st.markdown("### 💰 Potential Savings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.plotly_chart(
            create_gauge_chart(total_kwh, "Energy Savings (kWh)", max_value=max(10, total_kwh * 2), color="#667eea"),
            use_container_width=True
        )
    
    with col2:
        st.plotly_chart(
            create_gauge_chart(total_cost, "Cost Savings (₹)", max_value=max(100, total_cost * 2), color="#764ba2"),
            use_container_width=True
        )
    
    # Savings breakdown
    if actions:
        st.markdown("---")
        st.plotly_chart(create_savings_bar_chart(actions), use_container_width=True)
    
    # Recommendations
    st.markdown("---")
    st.markdown("### 💡 Smart Recommendations")
    
    if actions:
        for idx, action in enumerate(actions, 1):
            appliance = action.get('appliance', 'Unknown')
            icon = APPLIANCE_ICONS.get(appliance, "🔌")
            recommendation = action.get('recommendation') or action.get('action', 'No recommendation')
            kwh_save = action.get('estimated_kwh_saving', 0) or action.get('expected_kwh_saving', 0)
            cost_save = action.get('estimated_cost_saving', 0) or action.get('expected_cost_saving', 0)
            
            with st.expander(f"{icon} {appliance} - Save ₹{cost_save:.2f}", expanded=True):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"**Recommendation:**")
                    st.write(recommendation)
                
                with col2:
                    st.metric("Energy", f"{kwh_save:.2f} kWh")
                    st.metric("Cost", f"₹{cost_save:.2f}")
    else:
        st.info("No specific recommendations available.")
    
    # Download option
    st.markdown("---")
    st.markdown("### 📥 Export Report")
    
    col1, col2 = st.columns(2)
    
    with col1:
        json_str = json.dumps(plan, indent=2)
        st.download_button(
            label="📄 Download JSON",
            data=json_str,
            file_name=f"energy_plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
    
    with col2:
        # Create CSV
        if actions:
            df = pd.DataFrame(actions)
            csv = df.to_csv(index=False)
            st.download_button(
                label="📊 Download CSV",
                data=csv,
                file_name=f"energy_plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )

else:
    # Welcome screen
    st.markdown("""
    <div style="text-align: center; padding: 50px;">
        <img src="https://img.icons8.com/fluency/200/000000/energy-saving-bulb.png" width="150">
        <h2 style="color: #667eea; margin-top: 20px;">Welcome to AI Energy Optimizer!</h2>
        <p style="font-size: 18px; color: #666; margin-top: 15px;">
            Configure your settings in the sidebar and click <strong>"Generate Optimization Plan"</strong> to get started.
        </p>
        <p style="font-size: 16px; color: #888; margin-top: 10px;">
            Our AI will analyze your energy usage patterns and provide personalized recommendations to save energy and money.
        </p>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #888; padding: 20px;">
    <p>🎓 College Mini Project | Built with ❤️ using FastAPI, Streamlit & Microsoft Agent Framework</p>
    <p style="font-size: 12px;">Powered by Azure OpenAI & Prophet ML Models</p>
</div>
""", unsafe_allow_html=True)
