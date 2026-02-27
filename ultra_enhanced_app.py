"""
Ultra Enhanced Streamlit Dashboard - AI Energy Optimizer
---------------------------------------------------------
Features:
- Beautiful animated UI
- Appliance recommendations (brands/models)
- Detailed appliance specifications input
- Energy star ratings
- Product suggestions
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

# Configuration
BACKEND_BASE_URL = os.getenv("BACKEND_BASE_URL", "http://localhost:8000")

# Appliance database with recommendations
APPLIANCE_DATABASE = {
    "Air Conditioning": {
        "icon": "❄️",
        "brands": {
            "Daikin": {"model": "FTKF50TV", "star": 5, "power": "1.5 Ton", "price": "₹45,000"},
            "LG": {"model": "PS-Q19YNZE", "star": 5, "power": "1.5 Ton", "price": "₹42,000"},
            "Voltas": {"model": "185V JZJ", "star": 5, "power": "1.5 Ton", "price": "₹38,000"},
            "Blue Star": {"model": "IC518DBTU", "star": 5, "power": "1.5 Ton", "price": "₹40,000"}
        },
        "specs": ["Capacity (Ton)", "Star Rating", "Type (Split/Window)", "Age (Years)"]
    },
    "Refrigerator": {
        "icon": "🧊",
        "brands": {
            "Samsung": {"model": "RT28T3922", "star": 5, "power": "253L", "price": "₹28,000"},
            "LG": {"model": "GL-T292RPZY", "star": 5, "power": "260L", "price": "₹26,000"},
            "Whirlpool": {"model": "FP 263D", "star": 5, "power": "245L", "price": "₹24,000"},
            "Haier": {"model": "HRB-2764", "star": 4, "power": "256L", "price": "₹22,000"}
        },
        "specs": ["Capacity (Liters)", "Star Rating", "Type (Single/Double Door)", "Age (Years)"]
    },
    "Washing Machine": {
        "icon": "🧺",
        "brands": {
            "IFB": {"model": "Senator Aqua SX", "star": 5, "power": "8 Kg", "price": "₹32,000"},
            "Bosch": {"model": "WAJ2846IN", "star": 5, "power": "8 Kg", "price": "₹35,000"},
            "LG": {"model": "FHM1408BDL", "star": 5, "power": "8 Kg", "price": "₹30,000"},
            "Samsung": {"model": "WW80J4243MW", "star": 5, "power": "8 Kg", "price": "₹28,000"}
        },
        "specs": ["Capacity (Kg)", "Star Rating", "Type (Front/Top Load)", "Age (Years)"]
    },
    "TV": {
        "icon": "📺",
        "brands": {
            "Sony": {"model": "Bravia X80K", "star": 5, "power": "55 inch", "price": "₹65,000"},
            "Samsung": {"model": "Crystal 4K", "star": 5, "power": "55 inch", "price": "₹55,000"},
            "LG": {"model": "UR7500", "star": 5, "power": "55 inch", "price": "₹52,000"},
            "Mi": {"model": "Q1 QLED", "star": 4, "power": "55 inch", "price": "₹45,000"}
        },
        "specs": ["Screen Size (inch)", "Type (LED/OLED/QLED)", "Smart TV (Yes/No)", "Age (Years)"]
    },
    "Computer": {
        "icon": "💻",
        "brands": {
            "Dell": {"model": "Inspiron 15", "star": 4, "power": "65W", "price": "₹55,000"},
            "HP": {"model": "Pavilion 14", "star": 4, "power": "65W", "price": "₹52,000"},
            "Lenovo": {"model": "IdeaPad Slim 3", "star": 4, "power": "65W", "price": "₹48,000"},
            "Apple": {"model": "MacBook Air M2", "star": 5, "power": "30W", "price": "₹99,000"}
        },
        "specs": ["Type (Desktop/Laptop)", "Power Supply (W)", "Usage Hours/Day", "Age (Years)"]
    }
}

TIMEZONES = ["Asia/Kolkata", "UTC", "Europe/London", "America/New_York", "Asia/Singapore"]

# Page config
st.set_page_config(
    page_title="AI Energy Optimizer Pro",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced CSS with animations
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        animation: gradientShift 15s ease infinite;
    }
    
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    .dashboard-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 40px;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        animation: fadeInDown 0.8s ease;
    }
    
    @keyframes fadeInDown {
        from {
            opacity: 0;
            transform: translateY(-30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .feature-card {
        background: white;
        padding: 25px;
        border-radius: 15px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        margin: 15px 0;
        transition: all 0.3s ease;
        animation: fadeIn 0.6s ease;
    }
    
    .feature-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 25px rgba(0,0,0,0.2);
    }
    
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    .stButton>button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 15px 30px;
        border-radius: 30px;
        font-weight: 600;
        font-size: 16px;
        box-shadow: 0 8px 20px rgba(102,126,234,0.4);
        transition: all 0.3s ease;
        width: 100%;
    }
    
    .stButton>button:hover {
        transform: translateY(-3px);
        box-shadow: 0 12px 30px rgba(102,126,234,0.6);
    }
    
    .recommendation-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 25px;
        border-radius: 15px;
        margin: 15px 0;
        border-left: 5px solid #667eea;
        animation: slideInLeft 0.5s ease;
    }
    
    @keyframes slideInLeft {
        from {
            opacity: 0;
            transform: translateX(-30px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    .product-card {
        background: white;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        margin: 10px 0;
        border: 2px solid #e0e0e0;
        transition: all 0.3s ease;
    }
    
    .product-card:hover {
        border-color: #667eea;
        transform: scale(1.02);
    }
    
    .star-rating {
        color: #ffd700;
        font-size: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Helper functions
def create_animated_gauge(value, title, max_value=None, color="#667eea"):
    """Create animated gauge chart"""
    if max_value is None:
        max_value = value * 2 if value > 0 else 100
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': title, 'font': {'size': 24, 'color': '#2c3e50', 'family': 'Poppins'}},
        delta={'reference': max_value * 0.5, 'increasing': {'color': "#10b981"}},
        number={'font': {'size': 32, 'family': 'Poppins'}},
        gauge={
            'axis': {'range': [None, max_value], 'tickwidth': 2, 'tickcolor': color},
            'bar': {'color': color, 'thickness': 0.75},
            'bgcolor': "white",
            'borderwidth': 3,
            'bordercolor': color,
            'steps': [
                {'range': [0, max_value * 0.33], 'color': '#e8f5e9'},
                {'range': [max_value * 0.33, max_value * 0.66], 'color': '#fff9c4'},
                {'range': [max_value * 0.66, max_value], 'color': '#ffebee'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 6},
                'thickness': 0.85,
                'value': max_value * 0.9
            }
        }
    ))
    
    fig.update_layout(
        height=300,
        margin=dict(l=20, r=20, t=80, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        font={'color': "#2c3e50", 'family': "Poppins"}
    )
    
    return fig

def post_optimize_energy(payload):
    """Call backend API"""
    url = f"{BACKEND_BASE_URL}/optimize-energy"
    resp = requests.post(url, json=payload, timeout=60)
    resp.raise_for_status()
    return resp.json()

def show_product_recommendations(appliance_type):
    """Show product recommendations for appliance"""
    if appliance_type not in APPLIANCE_DATABASE:
        return
    
    data = APPLIANCE_DATABASE[appliance_type]
    st.markdown(f"### {data['icon']} Recommended {appliance_type}s")
    
    cols = st.columns(2)
    for idx, (brand, details) in enumerate(data['brands'].items()):
        with cols[idx % 2]:
            st.markdown(f"""
            <div class="product-card">
                <h4 style="color: #667eea; margin-bottom: 10px;">{brand} {details['model']}</h4>
                <p><span class="star-rating">{'⭐' * details['star']}</span> {details['star']} Star</p>
                <p><strong>Capacity:</strong> {details['power']}</p>
                <p><strong>Price:</strong> <span style="color: #10b981; font-size: 20px; font-weight: 600;">{details['price']}</span></p>
                <p style="font-size: 12px; color: #666;">Energy efficient & highly rated</p>
            </div>
            """, unsafe_allow_html=True)

# Initialize session state
if "plan" not in st.session_state:
    st.session_state.plan = None
if "appliance_details" not in st.session_state:
    st.session_state.appliance_details = {}

# Header
st.markdown("""
<div class="dashboard-header">
    <h1 style="font-size: 3rem; margin-bottom: 10px;">⚡ AI Energy Optimizer Pro</h1>
    <p style="font-size: 1.3rem; margin-top: 10px; opacity: 0.95;">
        Smart Home Energy Management powered by Advanced AI
    </p>
    <p style="font-size: 1rem; opacity: 0.85; margin-top: 15px;">
        🔮 Predict • 💡 Optimize • 💰 Save Energy & Money
    </p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("## ⚙️ Configuration Panel")
    
    # Household Info
    st.markdown("---")
    st.markdown("### 🏠 Household Information")
    hh_size = st.slider("👥 Number of people", 1, 10, 4)
    house_type = st.selectbox("🏡 House Type", ["Apartment", "Independent House", "Villa"])
    house_area = st.number_input("📐 Area (sq ft)", 500, 5000, 1200, 100)
    
    # Appliance Selection
    st.markdown("---")
    st.markdown("### 🔌 Select Your Appliances")
    
    selected_appliances = []
    appliance_specs = {}
    
    # Major Appliances with detailed inputs
    with st.expander("❄️ Air Conditioning", expanded=False):
        if st.checkbox("I have AC", key="has_ac"):
            selected_appliances.append("Air Conditioning")
            col1, col2 = st.columns(2)
            with col1:
                ac_capacity = st.selectbox("Capacity", ["1 Ton", "1.5 Ton", "2 Ton"], key="ac_cap")
                ac_star = st.selectbox("Star Rating", [3, 4, 5], index=2, key="ac_star")
            with col2:
                ac_type = st.selectbox("Type", ["Split", "Window"], key="ac_type")
                ac_age = st.number_input("Age (years)", 0, 20, 2, key="ac_age")
            appliance_specs["Air Conditioning"] = {
                "capacity": ac_capacity, "star": ac_star, "type": ac_type, "age": ac_age
            }
    
    with st.expander("🧊 Refrigerator", expanded=False):
        if st.checkbox("I have Refrigerator", key="has_fridge"):
            selected_appliances.append("Refrigerator")
            col1, col2 = st.columns(2)
            with col1:
                fridge_capacity = st.number_input("Capacity (L)", 100, 600, 250, key="fridge_cap")
                fridge_star = st.selectbox("Star Rating", [3, 4, 5], index=2, key="fridge_star")
            with col2:
                fridge_type = st.selectbox("Type", ["Single Door", "Double Door", "Side by Side"], key="fridge_type")
                fridge_age = st.number_input("Age (years)", 0, 20, 3, key="fridge_age")
            appliance_specs["Refrigerator"] = {
                "capacity": fridge_capacity, "star": fridge_star, "type": fridge_type, "age": fridge_age
            }
    
    # Quick selection for other appliances
    st.markdown("#### Other Appliances")
    col1, col2 = st.columns(2)
    with col1:
        if st.checkbox("🧺 Washing Machine"):
            selected_appliances.append("Washing Machine")
        if st.checkbox("🍽️ Dishwasher"):
            selected_appliances.append("Dishwasher")
        if st.checkbox("🔥 Microwave"):
            selected_appliances.append("Microwave")
    with col2:
        if st.checkbox("💻 Computer"):
            selected_appliances.append("Computer")
        if st.checkbox("🌡️ Heater"):
            selected_appliances.append("Heater")
        if st.checkbox("📺 TV"):
            selected_appliances.append("TV")
    
    # Location
    st.markdown("---")
    st.markdown("### 📍 Location")
    city = st.text_input("🌆 City", value="Mumbai, India")
    timezone = st.selectbox("🕐 Timezone", TIMEZONES, index=0)
    
    # Tariff
    st.markdown("---")
    st.markdown("### 💰 Electricity Tariff")
    rate_peak = st.number_input("⚡ Peak rate (₹/kWh)", 0.0, 50.0, 12.0, 0.5)
    rate_offpeak = st.number_input("🌙 Off-peak rate (₹/kWh)", 0.0, 50.0, 7.5, 0.5)
    
    col1, col2 = st.columns(2)
    with col1:
        peak_start = st.time_input("Peak start", datetime.now().replace(hour=18, minute=0).time())
    with col2:
        peak_end = st.time_input("Peak end", datetime.now().replace(hour=22, minute=0).time())

# Main content
col1, col2, col3 = st.columns([2, 2, 1])

with col1:
    if st.button("🚀 Generate Optimization Plan", use_container_width=True):
        if not selected_appliances:
            st.error("⚠️ Please select at least one appliance!")
        else:
            with st.spinner("🔄 AI is analyzing your energy usage..."):
                try:
                    payload = {
                        "hh_size": hh_size,
                        "appliances_present": selected_appliances,
                        "latitude": 18.6298,
                        "longitude": 73.7997,
                        "timezone": timezone,
                        "rate_peak": rate_peak,
                        "rate_offpeak": rate_offpeak,
                        "tariff_peak_start": peak_start.strftime("%H:%M"),
                        "tariff_peak_end": peak_end.strftime("%H:%M")
                    }
                    
                    plan = post_optimize_energy(payload)
                    st.session_state.plan = plan
                    st.session_state.appliance_details = appliance_specs
                    
                    st.success("✅ Optimization Complete!")
                    time.sleep(0.5)
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")

with col2:
    if st.button("🛒 View Product Recommendations", use_container_width=True):
        st.session_state.show_products = True
        st.rerun()

with col3:
    if st.button("🔄 Reset", use_container_width=True):
        st.session_state.plan = None
        st.session_state.show_products = False
        st.rerun()

# Display Results
if st.session_state.plan:
    plan = st.session_state.plan
    
    # Weather
    weather = plan.get("weather", {})
    if weather:
        st.markdown("### 🌤️ Tomorrow's Weather Forecast")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("🌡️ High", f"{weather.get('temp_high', 'N/A')}°C", delta="2°C")
        with col2:
            st.metric("🌡️ Low", f"{weather.get('temp_low', 'N/A')}°C", delta="-1°C")
        with col3:
            st.metric("☁️ Condition", weather.get('condition', 'N/A'))
        with col4:
            st.metric("📅 Date", weather.get('date', 'N/A'))
    
    st.markdown("---")
    
    # Summary
    summary = plan.get("plan", {}).get("summary", "") or plan.get("summary", "")
    if summary:
        st.markdown("### 📊 AI Analysis")
        st.info(summary)
    
    st.markdown("---")
    
    # Savings
    actions = plan.get("plan", {}).get("actions", []) or plan.get("actions", [])
    total_kwh = sum(a.get("estimated_kwh_saving", 0) or a.get("expected_kwh_saving", 0) for a in actions)
    total_cost = sum(a.get("estimated_cost_saving", 0) or a.get("expected_cost_saving", 0) for a in actions)
    
    st.markdown("### 💰 Your Potential Savings")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.plotly_chart(
            create_animated_gauge(total_kwh, "Daily Energy Savings (kWh)", max_value=max(10, total_kwh * 2), color="#667eea"),
            use_container_width=True
        )
    
    with col2:
        st.plotly_chart(
            create_animated_gauge(total_cost, "Daily Cost Savings (₹)", max_value=max(100, total_cost * 2), color="#764ba2"),
            use_container_width=True
        )
    
    with col3:
        monthly_savings = total_cost * 30
        yearly_savings = total_cost * 365
        st.markdown(f"""
        <div class="feature-card" style="text-align: center;">
            <h3 style="color: #667eea;">💵 Projected Savings</h3>
            <p style="font-size: 24px; color: #10b981; font-weight: 600;">₹{monthly_savings:.0f}/month</p>
            <p style="font-size: 18px; color: #059669;">₹{yearly_savings:.0f}/year</p>
            <p style="font-size: 14px; color: #666; margin-top: 10px;">Based on current usage patterns</p>
        </div>
        """, unsafe_allow_html=True)

    # Recommendations
    st.markdown("---")
    st.markdown("### 💡 Smart Recommendations")
    
    if actions:
        for idx, action in enumerate(actions, 1):
            appliance = action.get('appliance', 'Unknown')
            icon = APPLIANCE_DATABASE.get(appliance, {}).get('icon', '🔌')
            recommendation = action.get('recommendation') or action.get('action', 'No recommendation')
            kwh_save = action.get('estimated_kwh_saving', 0) or action.get('expected_kwh_saving', 0)
            cost_save = action.get('estimated_cost_saving', 0) or action.get('expected_cost_saving', 0)
            
            with st.expander(f"{icon} {appliance} - Save ₹{cost_save:.2f}/day", expanded=True):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"**🎯 Recommendation:**")
                    st.write(recommendation)
                    
                    # Show appliance specs if available
                    if appliance in st.session_state.appliance_details:
                        specs = st.session_state.appliance_details[appliance]
                        st.markdown(f"**📋 Your {appliance} Details:**")
                        st.write(f"• {', '.join([f'{k}: {v}' for k, v in specs.items()])}")
                
                with col2:
                    st.metric("⚡ Energy", f"{kwh_save:.2f} kWh")
                    st.metric("💰 Cost", f"₹{cost_save:.2f}")
                    st.metric("📅 Monthly", f"₹{cost_save * 30:.0f}")
    
    st.markdown("---")
    
    # Charts
    if actions:
        st.markdown("### 📊 Savings Breakdown")
        
        # Create dataframe
        df = pd.DataFrame([{
            'Appliance': a.get('appliance', 'Unknown'),
            'kWh Saved': a.get('estimated_kwh_saving', 0) or a.get('expected_kwh_saving', 0),
            'Cost Saved (₹)': a.get('estimated_cost_saving', 0) or a.get('expected_cost_saving', 0)
        } for a in actions])
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.bar(df, x='Appliance', y='kWh Saved', 
                        title='Energy Savings by Appliance',
                        color='kWh Saved',
                        color_continuous_scale='Viridis')
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.pie(df, values='Cost Saved (₹)', names='Appliance',
                        title='Cost Savings Distribution',
                        color_discrete_sequence=px.colors.sequential.RdBu)
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    # Export
    st.markdown("---")
    st.markdown("### 📥 Export Your Report")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        json_str = json.dumps(plan, indent=2)
        st.download_button(
            label="📄 Download JSON",
            data=json_str,
            file_name=f"energy_plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True
        )
    
    with col2:
        if actions:
            df = pd.DataFrame(actions)
            csv = df.to_csv(index=False)
            st.download_button(
                label="📊 Download CSV",
                data=csv,
                file_name=f"energy_plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
    
    with col3:
        if st.button("📧 Email Report", use_container_width=True):
            # Show email input dialog
            with st.form("email_form"):
                st.markdown("### 📧 Send Report via Email")
                recipient_email = st.text_input("Email Address", placeholder="your-email@example.com")
                recipient_name = st.text_input("Your Name", value="User")
                submit = st.form_submit_button("Send Email")
                
                if submit:
                    if not recipient_email:
                        st.error("⚠️ Please enter an email address!")
                    else:
                        with st.spinner("📤 Sending email..."):
                            try:
                                result = send_simple_email(plan, recipient_email, recipient_name)
                                if result["status"] == "success":
                                    st.success(f"✅ {result['message']}")
                                else:
                                    st.error(f"❌ {result['message']}")
                            except Exception as e:
                                st.error(f"❌ Email error: {str(e)}")

# Product Recommendations Section
if st.session_state.get('show_products', False):
    st.markdown("---")
    st.markdown("## 🛒 Recommended Energy-Efficient Products")
    
    tabs = st.tabs([f"{APPLIANCE_DATABASE[app]['icon']} {app}" for app in APPLIANCE_DATABASE.keys()])
    
    for idx, (appliance, tab) in enumerate(zip(APPLIANCE_DATABASE.keys(), tabs)):
        with tab:
            show_product_recommendations(appliance)
            
            st.markdown("### 💡 Why Upgrade?")
            st.info(f"""
            - ⭐ 5-star rated appliances use 30-40% less energy
            - 💰 Payback period: 2-3 years through savings
            - 🌱 Reduce carbon footprint significantly
            - 🔧 Modern features & better performance
            """)

# Welcome screen
else:
    if not st.session_state.plan:
        st.markdown("""
        <div style="text-align: center; padding: 60px 20px;">
            <img src="https://img.icons8.com/fluency/200/000000/energy-saving-bulb.png" width="180">
            <h2 style="color: #667eea; margin-top: 30px; font-size: 2.5rem;">Welcome to AI Energy Optimizer Pro!</h2>
            <p style="font-size: 1.2rem; color: #666; margin-top: 20px; max-width: 800px; margin-left: auto; margin-right: auto;">
                Configure your household settings in the sidebar, select your appliances with detailed specifications,
                and click <strong>"Generate Optimization Plan"</strong> to get AI-powered recommendations.
            </p>
            <p style="font-size: 1rem; color: #888; margin-top: 15px;">
                Our advanced AI analyzes weather patterns, predicts energy consumption, and provides personalized 
                recommendations to help you save money and reduce environmental impact.
            </p>
        </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #888; padding: 30px 20px;">
    <p style="font-size: 16px; margin-bottom: 10px;">🎓 Advanced College Mini Project</p>
    <p style="font-size: 14px;">Built with ❤️ using FastAPI • Streamlit • Microsoft Agent Framework • Prophet ML</p>
    <p style="font-size: 12px; margin-top: 10px; opacity: 0.8;">Powered by Azure OpenAI & Advanced Analytics</p>
</div>
""", unsafe_allow_html=True)
