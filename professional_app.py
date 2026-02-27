"""
Professional Energy Optimizer Dashboard
----------------------------------------
Industry-level structure with ML integration
"""

import os
import json
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import numpy as np
from ml_predictor import EnergyPredictor, calculate_peak_offpeak_cost, optimize_usage_schedule
from simple_email import send_simple_email

# Page config
st.set_page_config(
    page_title="Professional Energy Optimizer",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background: #f8fafc;
    }
    
    .header-section {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        padding: 2rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        border-left: 4px solid #10b981;
    }
    
    .stButton>button {
        background: linear-gradient(90deg, #10b981 0%, #059669 100%);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        font-weight: 600;
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# Appliance database
APPLIANCE_DATABASE = {
    "Air Conditioner": {"icon": "❄️", "typical_power": 1500, "category": "Cooling"},
    "Refrigerator": {"icon": "🧊", "typical_power": 150, "category": "Cooling"},
    "Washing Machine": {"icon": "🧺", "typical_power": 500, "category": "Cleaning"},
    "TV": {"icon": "📺", "typical_power": 100, "category": "Entertainment"},
    "Computer": {"icon": "💻", "typical_power": 200, "category": "Electronics"},
    "Heater": {"icon": "🌡️", "typical_power": 2000, "category": "Heating"},
    "Dishwasher": {"icon": "🍽️", "typical_power": 1800, "category": "Cleaning"},
    "Microwave": {"icon": "🔥", "typical_power": 1200, "category": "Cooking"},
    "Fan": {"icon": "🌀", "typical_power": 75, "category": "Cooling"},
    "Lights": {"icon": "💡", "typical_power": 60, "category": "Lighting"}
}

# Product recommendations database
PRODUCT_RECOMMENDATIONS = {
    "Air Conditioner": [
        {"brand": "Voltas", "model": "185V JZJ", "star": 5, "capacity": "1.5 Ton", "power": 1050, "price": 38000, "savings": "30%"},
        {"brand": "Daikin", "model": "FTKF50TV", "star": 5, "capacity": "1.5 Ton", "power": 1100, "price": 45000, "savings": "27%"},
        {"brand": "LG", "model": "PS-Q19YNZE", "star": 5, "capacity": "1.5 Ton", "power": 1080, "price": 42000, "savings": "28%"},
        {"brand": "Blue Star", "model": "IC518DBTU", "star": 5, "capacity": "1.5 Ton", "power": 1120, "price": 40000, "savings": "26%"}
    ],
    "Refrigerator": [
        {"brand": "Whirlpool", "model": "FP 263D", "star": 5, "capacity": "245L", "power": 95, "price": 24000, "savings": "37%"},
        {"brand": "Samsung", "model": "RT28T3922", "star": 5, "capacity": "253L", "power": 100, "price": 28000, "savings": "33%"},
        {"brand": "LG", "model": "GL-T292RPZY", "star": 5, "capacity": "260L", "power": 98, "price": 26000, "savings": "35%"},
        {"brand": "Haier", "model": "HRB-2764", "star": 4, "capacity": "256L", "power": 110, "price": 22000, "savings": "27%"}
    ],
    "Washing Machine": [
        {"brand": "Samsung", "model": "WW80J4243MW", "star": 5, "capacity": "8 Kg", "power": 350, "price": 28000, "savings": "30%"},
        {"brand": "IFB", "model": "Senator Aqua SX", "star": 5, "capacity": "8 Kg", "power": 360, "price": 32000, "savings": "28%"},
        {"brand": "LG", "model": "FHM1408BDL", "star": 5, "capacity": "8 Kg", "power": 355, "price": 30000, "savings": "29%"},
        {"brand": "Bosch", "model": "WAJ2846IN", "star": 5, "capacity": "8 Kg", "power": 365, "price": 35000, "savings": "27%"}
    ],
    "TV": [
        {"brand": "Mi", "model": "Q1 QLED 55", "star": 4, "capacity": "55 inch", "power": 85, "price": 45000, "savings": "15%"},
        {"brand": "LG", "model": "UR7500 55", "star": 5, "capacity": "55 inch", "power": 80, "price": 52000, "savings": "20%"},
        {"brand": "Samsung", "model": "Crystal 4K 55", "star": 5, "capacity": "55 inch", "power": 82, "price": 55000, "savings": "18%"},
        {"brand": "Sony", "model": "Bravia X80K 55", "star": 5, "capacity": "55 inch", "power": 78, "price": 65000, "savings": "22%"}
    ],
    "Computer": [
        {"brand": "Apple", "model": "MacBook Air M2", "star": 5, "capacity": "13 inch", "power": 30, "price": 99000, "savings": "85%"},
        {"brand": "Lenovo", "model": "IdeaPad Slim 3", "star": 4, "capacity": "15 inch", "power": 65, "price": 48000, "savings": "67%"},
        {"brand": "HP", "model": "Pavilion 14", "star": 4, "capacity": "14 inch", "power": 65, "price": 52000, "savings": "67%"},
        {"brand": "Dell", "model": "Inspiron 15", "star": 4, "capacity": "15 inch", "power": 65, "price": 55000, "savings": "67%"}
    ],
    "Heater": [
        {"brand": "Bajaj", "model": "New Shakti 25L", "star": 5, "capacity": "25L", "power": 1400, "price": 10000, "savings": "30%"},
        {"brand": "Racold", "model": "Omnis Lux 25L", "star": 5, "capacity": "25L", "power": 1450, "price": 12000, "savings": "27%"},
        {"brand": "AO Smith", "model": "HSE-SAS 25L", "star": 5, "capacity": "25L", "power": 1420, "price": 15000, "savings": "29%"},
        {"brand": "Havells", "model": "Monza EC 25L", "star": 5, "capacity": "25L", "power": 1480, "price": 11000, "savings": "26%"}
    ],
    "Dishwasher": [
        {"brand": "Bosch", "model": "SMS66GI01I", "star": 4, "capacity": "12 Place", "power": 1300, "price": 45000, "savings": "28%"},
        {"brand": "IFB", "model": "Neptune VX", "star": 4, "capacity": "12 Place", "power": 1350, "price": 38000, "savings": "25%"},
        {"brand": "Voltas Beko", "model": "DF14S", "star": 4, "capacity": "14 Place", "power": 1320, "price": 35000, "savings": "27%"},
        {"brand": "Faber", "model": "FFSD 8PR 14S", "star": 4, "capacity": "14 Place", "power": 1340, "price": 40000, "savings": "26%"}
    ],
    "Microwave": [
        {"brand": "Samsung", "model": "MC28H5025VK", "star": 4, "capacity": "28L", "power": 900, "price": 14000, "savings": "25%"},
        {"brand": "IFB", "model": "30SC4", "star": 4, "capacity": "30L", "power": 920, "price": 15000, "savings": "23%"},
        {"brand": "LG", "model": "MC2846BG", "star": 4, "capacity": "28L", "power": 910, "price": 13500, "savings": "24%"},
        {"brand": "Whirlpool", "model": "MAGICOOK 30L", "star": 4, "capacity": "30L", "power": 930, "price": 14500, "savings": "22%"}
    ],
    "Fan": [
        {"brand": "Atomberg", "model": "Efficio", "star": 5, "capacity": "1200mm", "power": 28, "price": 3500, "savings": "63%"},
        {"brand": "Crompton", "model": "HS Plus", "star": 5, "capacity": "1200mm", "power": 35, "price": 3200, "savings": "53%"},
        {"brand": "Orient", "model": "Aeroquiet", "star": 5, "capacity": "1200mm", "power": 32, "price": 3000, "savings": "57%"},
        {"brand": "Havells", "model": "Stealth Air", "star": 5, "capacity": "1200mm", "power": 30, "price": 3800, "savings": "60%"}
    ],
    "Lights": [
        {"brand": "Philips", "model": "LED 9W", "star": 5, "capacity": "9W", "power": 9, "price": 200, "savings": "85%"},
        {"brand": "Syska", "model": "LED 9W", "star": 5, "capacity": "9W", "power": 9, "price": 150, "savings": "85%"},
        {"brand": "Wipro", "model": "LED 9W", "star": 5, "capacity": "9W", "power": 9, "price": 180, "savings": "85%"},
        {"brand": "Bajaj", "model": "LED 9W", "star": 5, "capacity": "9W", "power": 9, "price": 160, "savings": "85%"}
    ]
}

# Initialize session state
if "ml_model" not in st.session_state:
    st.session_state.ml_model = EnergyPredictor()
if "appliance_data" not in st.session_state:
    st.session_state.appliance_data = {}
if "show_results" not in st.session_state:
    st.session_state.show_results = False

# Header
st.markdown("""
<div class="header-section">
    <h1 style="font-size: 2.5rem; margin-bottom: 0.5rem;">⚡ Professional Energy Optimizer</h1>
    <p style="font-size: 1.1rem; opacity: 0.95;">
        Smart energy management and optimization system
    </p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("## 🔧 Configuration")
    
    # Appliance selection
    st.markdown("### 🔌 Select Appliances")
    appliance_options = list(APPLIANCE_DATABASE.keys())
    selected_appliances = st.multiselect(
        "Choose your appliances:",
        appliance_options,
        help="Select all appliances in your home"
    )
    
    st.markdown("---")
    
    # Dynamic inputs
    appliance_data = {}
    for appliance in selected_appliances:
        icon = APPLIANCE_DATABASE[appliance]["icon"]
        typical_power = APPLIANCE_DATABASE[appliance]["typical_power"]
        
        with st.expander(f"{icon} {appliance}", expanded=False):
            power = st.number_input(
                "Power (W)",
                min_value=1,
                value=typical_power,
                key=f"{appliance}_power"
            )
            hours = st.slider(
                "Hours/Day",
                0.0, 24.0, 8.0,
                key=f"{appliance}_hours"
            )
            quantity = st.number_input(
                "Quantity",
                min_value=1,
                value=1,
                key=f"{appliance}_qty"
            )
            
            appliance_data[appliance] = {
                "power_watts": power,
                "hours_per_day": hours,
                "quantity": quantity
            }
    
    st.markdown("---")
    
    # Electricity rates
    st.markdown("### 💰 Electricity Rates")
    rate_peak = st.number_input("Peak Rate (₹/kWh)", 0.0, 50.0, 12.0, 0.5)
    rate_offpeak = st.number_input("Off-Peak Rate (₹/kWh)", 0.0, 50.0, 7.5, 0.5)
    
    st.markdown("---")
    
    # Generate button
    if st.button("🚀 Analyze", use_container_width=True):
        if not selected_appliances:
            st.error("⚠️ Select at least one appliance!")
        else:
            st.session_state.appliance_data = appliance_data
            st.session_state.rate_peak = rate_peak
            st.session_state.rate_offpeak = rate_offpeak
            st.session_state.show_results = True
            
            # Train model
            with st.spinner("🔄 Analyzing your data..."):
                result = st.session_state.ml_model.train(appliance_data)
                st.session_state.ml_result = result
            
            st.rerun()

# Main content
if st.session_state.show_results and st.session_state.appliance_data:
    appliance_data = st.session_state.appliance_data
    rate_peak = st.session_state.rate_peak
    rate_offpeak = st.session_state.rate_offpeak
    ml_model = st.session_state.ml_model
    
    # Analysis Results
    st.markdown("### 📊 Energy Consumption Analysis")
    prediction = ml_model.predict_monthly_consumption(appliance_data)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            "Daily Consumption",
            f"{prediction['daily_total']:.2f} kWh",
            help="Estimated daily consumption"
        )
    with col2:
        st.metric(
            "Monthly Consumption",
            f"{prediction['monthly_total']:.2f} kWh"
        )
    with col3:
        st.metric(
            "Yearly Consumption",
            f"{prediction['yearly_total']:.2f} kWh"
        )
    
    st.markdown("---")
    
    # Peak vs Off-Peak Analysis
    st.markdown("### ⚡ Peak vs Off-Peak Cost Analysis")
    
    cost_breakdown = calculate_peak_offpeak_cost(
        prediction['daily_total'],
        rate_peak,
        rate_offpeak
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Peak vs Off-Peak consumption chart
        fig = go.Figure(data=[
            go.Bar(
                name='Peak Hours',
                x=['Consumption (kWh)', 'Cost (₹)'],
                y=[cost_breakdown['peak_kwh'], cost_breakdown['peak_cost']],
                marker_color='#ef4444'
            ),
            go.Bar(
                name='Off-Peak Hours',
                x=['Consumption (kWh)', 'Cost (₹)'],
                y=[cost_breakdown['offpeak_kwh'], cost_breakdown['offpeak_cost']],
                marker_color='#10b981'
            )
        ])
        fig.update_layout(
            title='Peak vs Off-Peak Comparison',
            barmode='group',
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Cost distribution pie chart
        fig = go.Figure(data=[go.Pie(
            labels=['Peak Cost', 'Off-Peak Cost'],
            values=[cost_breakdown['peak_cost'], cost_breakdown['offpeak_cost']],
            marker_colors=['#ef4444', '#10b981'],
            hole=0.4
        )])
        fig.update_layout(
            title='Daily Cost Distribution',
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Appliance-wise breakdown
    st.markdown("### 🔌 Appliance-wise Energy Usage")
    
    breakdown_data = []
    for appliance, daily_kwh in prediction['breakdown'].items():
        data = appliance_data[appliance]
        monthly_kwh = daily_kwh * 30
        monthly_cost = monthly_kwh * ((rate_peak + rate_offpeak) / 2)
        
        breakdown_data.append({
            'Appliance': appliance,
            'Power (W)': data['power_watts'],
            'Hours/Day': data['hours_per_day'],
            'Daily kWh': round(daily_kwh, 2),
            'Monthly kWh': round(monthly_kwh, 2),
            'Monthly Cost (₹)': round(monthly_cost, 2)
        })
    
    df = pd.DataFrame(breakdown_data)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Bar chart
        fig = px.bar(
            df,
            x='Appliance',
            y='Monthly Cost (₹)',
            color='Monthly Cost (₹)',
            color_continuous_scale='Greens',
            title='Monthly Cost by Appliance'
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Pie chart
        fig = px.pie(
            df,
            values='Monthly kWh',
            names='Appliance',
            title='Energy Consumption Distribution'
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Data table
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # Optimization suggestions
    st.markdown("### 💡 Smart Optimization Recommendations")
    
    optimization = optimize_usage_schedule(appliance_data, rate_peak, rate_offpeak)
    
    if optimization['suggestions']:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(
                "Daily Savings Potential",
                f"₹{optimization['total_daily_savings']:.2f}"
            )
        with col2:
            st.metric(
                "Monthly Savings",
                f"₹{optimization['total_monthly_savings']:.2f}"
            )
        with col3:
            st.metric(
                "Yearly Savings",
                f"₹{optimization['total_yearly_savings']:.2f}"
            )
        
        st.markdown("#### 📋 Actionable Recommendations:")
        
        for idx, suggestion in enumerate(optimization['suggestions'], 1):
            with st.expander(f"{idx}. {suggestion['appliance']} - Save ₹{suggestion['monthly_savings']:.0f}/month", expanded=True):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.write(f"**💡 Recommendation:** {suggestion['recommendation']}")
                    st.write(f"**Current Cost:** ₹{suggestion['current_cost']:.2f}/day")
                    st.write(f"**Optimized Cost:** ₹{suggestion['optimized_cost']:.2f}/day")
                
                with col2:
                    st.metric("Daily Savings", f"₹{suggestion['daily_savings']:.2f}")
                    st.metric("Monthly Savings", f"₹{suggestion['monthly_savings']:.2f}")
    else:
        st.info("💡 Your current usage pattern is already optimized!")
    
    st.markdown("---")
    
    # Product Recommendations
    st.markdown("### 🛒 Energy-Efficient Product Recommendations")
    st.info("💡 Upgrade to these energy-efficient alternatives to save more on your electricity bills!")
    
    # Show recommendations for each appliance
    for appliance in selected_appliances:
        if appliance in PRODUCT_RECOMMENDATIONS:
            with st.expander(f"{APPLIANCE_DATABASE[appliance]['icon']} {appliance} - Recommended Alternatives", expanded=False):
                current_power = appliance_data[appliance]['power_watts']
                st.write(f"**Your Current {appliance}:** {current_power}W")
                st.write("**Recommended Energy-Efficient Models:**")
                
                recommendations = PRODUCT_RECOMMENDATIONS[appliance]
                
                # Create columns for product cards
                cols = st.columns(2)
                for idx, product in enumerate(recommendations[:4]):  # Show top 4
                    with cols[idx % 2]:
                        # Calculate savings
                        power_saving = current_power - product['power']
                        monthly_saving = (power_saving * appliance_data[appliance]['hours_per_day'] * 30 / 1000) * ((rate_peak + rate_offpeak) / 2)
                        
                        st.markdown(f"""
                        <div style="background: white; padding: 1rem; border-radius: 8px; border: 1px solid #e5e7eb; margin-bottom: 1rem;">
                            <h4 style="color: #10b981; margin: 0 0 0.5rem 0;">{product['brand']} {product['model']}</h4>
                            <p style="margin: 0.25rem 0;"><strong>⭐ {product['star']} Star</strong> | {product['capacity']}</p>
                            <p style="margin: 0.25rem 0;">💡 Power: {product['power']}W (saves {power_saving}W)</p>
                            <p style="margin: 0.25rem 0;">💰 Price: ₹{product['price']:,}</p>
                            <p style="margin: 0.25rem 0; color: #10b981;"><strong>📉 Energy Savings: {product['savings']}</strong></p>
                            <p style="margin: 0.25rem 0; color: #2563eb;"><strong>💵 Monthly Bill Savings: ₹{monthly_saving:.0f}</strong></p>
                        </div>
                        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Export options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        report_data = {
            "prediction": prediction,
            "cost_breakdown": cost_breakdown,
            "optimization": optimization,
            "appliances": len(appliance_data)
        }
        st.download_button(
            "📄 Download Report (JSON)",
            json.dumps(report_data, indent=2),
            f"energy_report_{datetime.now().strftime('%Y%m%d')}.json",
            "application/json"
        )
    
    with col2:
        csv = df.to_csv(index=False)
        st.download_button(
            "📊 Download Data (CSV)",
            csv,
            f"energy_data_{datetime.now().strftime('%Y%m%d')}.csv",
            "text/csv"
        )
    
    with col3:
        if st.button("🔄 Start Over"):
            st.session_state.show_results = False
            st.session_state.appliance_data = {}
            st.rerun()

else:
    # Welcome screen
    st.markdown("""
    <div style="text-align: center; padding: 3rem; background: white; border-radius: 16px; margin: 2rem 0;">
        <h2 style="color: #10b981; margin-bottom: 1rem;">Welcome to Professional Energy Optimizer</h2>
        <p style="font-size: 1.1rem; color: #64748b; margin-bottom: 1.5rem;">
            Smart energy management and cost optimization system
        </p>
        <div style="display: flex; justify-content: center; gap: 2rem; margin-top: 2rem;">
            <div style="text-align: center;">
                <div style="font-size: 2rem; margin-bottom: 0.5rem;">📊</div>
                <div style="font-weight: 600;">Smart Analysis</div>
                <div style="font-size: 0.875rem; color: #64748b;">Detailed Insights</div>
            </div>
            <div style="text-align: center;">
                <div style="font-size: 2rem; margin-bottom: 0.5rem;">📈</div>
                <div style="font-weight: 600;">Advanced Analytics</div>
                <div style="font-size: 0.875rem; color: #64748b;">Interactive Charts</div>
            </div>
            <div style="text-align: center;">
                <div style="font-size: 2rem; margin-bottom: 0.5rem;">⚡</div>
                <div style="font-weight: 600;">Smart Optimization</div>
                <div style="font-size: 0.875rem; color: #64748b;">Cost Reduction</div>
            </div>
        </div>
        <p style="margin-top: 2rem; color: #64748b;">
            👈 Configure your appliances in the sidebar to get started
        </p>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #64748b; padding: 1rem;">
    <p style="font-size: 0.875rem;">
        🎓 Professional Energy Optimizer | Smart Analytics | Cost Optimization System
    </p>
</div>
""", unsafe_allow_html=True)
