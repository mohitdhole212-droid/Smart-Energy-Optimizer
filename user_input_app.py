"""
Smart Energy Optimizer with Detailed User Input
------------------------------------------------
Users input their current appliances with specifications
System recommends energy-efficient alternatives
"""

import os
import json
import requests
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from simple_email import send_simple_email

# Configuration
BACKEND_BASE_URL = os.getenv("BACKEND_BASE_URL", "http://localhost:8000")

# Comprehensive appliance database with alternatives
APPLIANCE_DATABASE = {
    "Air Conditioner": {
        "icon": "❄️",
        "typical_power": 1500,
        "alternatives": [
            {"brand": "Voltas", "model": "185V JZJ", "star": 5, "capacity": "1.5 Ton", "power": 1050, "price": 38000, "savings": "30%", "image": "https://images.unsplash.com/photo-1631545806609-4b0e36e4c824?w=400"},
            {"brand": "Daikin", "model": "FTKF50TV", "star": 5, "capacity": "1.5 Ton", "power": 1100, "price": 45000, "savings": "27%", "image": "https://images.unsplash.com/photo-1585338107529-13afc5f02586?w=400"},
            {"brand": "LG", "model": "PS-Q19YNZE", "star": 5, "capacity": "1.5 Ton", "power": 1080, "price": 42000, "savings": "28%", "image": "https://images.unsplash.com/photo-1631545806609-4b0e36e4c824?w=400"},
            {"brand": "Blue Star", "model": "IC518DBTU", "star": 5, "capacity": "1.5 Ton", "power": 1120, "price": 40000, "savings": "26%", "image": "https://images.unsplash.com/photo-1585338107529-13afc5f02586?w=400"}
        ]
    },
    "Refrigerator": {
        "icon": "🧊",
        "typical_power": 150,
        "alternatives": [
            {"brand": "Whirlpool", "model": "FP 263D", "star": 5, "capacity": "245L", "power": 95, "price": 24000, "savings": "37%", "image": "https://images.unsplash.com/photo-1571175443880-49e1d25b2bc5?w=400&q=80"},
            {"brand": "Samsung", "model": "RT28T3922", "star": 5, "capacity": "253L", "power": 100, "price": 28000, "savings": "33%", "image": "https://images.unsplash.com/photo-1571175443880-49e1d25b2bc5?w=400&q=80"},
            {"brand": "LG", "model": "GL-T292RPZY", "star": 5, "capacity": "260L", "power": 98, "price": 26000, "savings": "35%", "image": "https://images.unsplash.com/photo-1584568694244-14fbdf83bd30?w=400&q=80"},
            {"brand": "Haier", "model": "HRB-2764", "star": 4, "capacity": "256L", "power": 110, "price": 22000, "savings": "27%", "image": "https://images.unsplash.com/photo-1571175443880-49e1d25b2bc5?w=400&q=80"}
        ]
    },
    "Washing Machine": {
        "icon": "🧺",
        "typical_power": 500,
        "alternatives": [
            {"brand": "Samsung", "model": "WW80J4243MW", "star": 5, "capacity": "8 Kg", "power": 350, "price": 28000, "savings": "30%", "image": "https://images.unsplash.com/photo-1626806787461-102c1bfaaea1?w=400&q=80"},
            {"brand": "IFB", "model": "Senator Aqua SX", "star": 5, "capacity": "8 Kg", "power": 360, "price": 32000, "savings": "28%", "image": "https://images.unsplash.com/photo-1626806787461-102c1bfaaea1?w=400&q=80"},
            {"brand": "LG", "model": "FHM1408BDL", "star": 5, "capacity": "8 Kg", "power": 355, "price": 30000, "savings": "29%", "image": "https://images.unsplash.com/photo-1604335399105-a0c585fd81a1?w=400&q=80"},
            {"brand": "Bosch", "model": "WAJ2846IN", "star": 5, "capacity": "8 Kg", "power": 365, "price": 35000, "savings": "27%", "image": "https://images.unsplash.com/photo-1626806787461-102c1bfaaea1?w=400&q=80"}
        ]
    },
    "TV": {
        "icon": "📺",
        "typical_power": 100,
        "alternatives": [
            {"brand": "Mi", "model": "Q1 QLED 55", "star": 4, "capacity": "55 inch", "power": 85, "price": 45000, "savings": "15%", "image": "https://images.unsplash.com/photo-1593359677879-a4bb92f829d1?w=400&q=80"},
            {"brand": "LG", "model": "UR7500 55", "star": 5, "capacity": "55 inch", "power": 80, "price": 52000, "savings": "20%", "image": "https://images.unsplash.com/photo-1593359677879-a4bb92f829d1?w=400&q=80"},
            {"brand": "Samsung", "model": "Crystal 4K 55", "star": 5, "capacity": "55 inch", "power": 82, "price": 55000, "savings": "18%", "image": "https://images.unsplash.com/photo-1593359677879-a4bb92f829d1?w=400&q=80"},
            {"brand": "Sony", "model": "Bravia X80K 55", "star": 5, "capacity": "55 inch", "power": 78, "price": 65000, "savings": "22%", "image": "https://images.unsplash.com/photo-1593359677879-a4bb92f829d1?w=400&q=80"}
        ]
    },
    "Computer": {
        "icon": "💻",
        "typical_power": 200,
        "alternatives": [
            {"brand": "Apple", "model": "MacBook Air M2", "star": 5, "capacity": "13 inch", "power": 30, "price": 99000, "savings": "85%", "image": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=400&q=80"},
            {"brand": "Lenovo", "model": "IdeaPad Slim 3", "star": 4, "capacity": "15 inch", "power": 65, "price": 48000, "savings": "67%", "image": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400&q=80"},
            {"brand": "HP", "model": "Pavilion 14", "star": 4, "capacity": "14 inch", "power": 65, "price": 52000, "savings": "67%", "image": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400&q=80"},
            {"brand": "Dell", "model": "Inspiron 15", "star": 4, "capacity": "15 inch", "power": 65, "price": 55000, "savings": "67%", "image": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400&q=80"}
        ]
    },
    "Heater": {
        "icon": "🌡️",
        "typical_power": 2000,
        "alternatives": [
            {"brand": "Bajaj", "model": "New Shakti 25L", "star": 5, "capacity": "25L", "power": 1400, "price": 10000, "savings": "30%", "image": "https://images.unsplash.com/photo-1585771724684-38269d6639fd?w=400&q=80"},
            {"brand": "Racold", "model": "Omnis Lux 25L", "star": 5, "capacity": "25L", "power": 1450, "price": 12000, "savings": "27%", "image": "https://images.unsplash.com/photo-1585771724684-38269d6639fd?w=400&q=80"},
            {"brand": "AO Smith", "model": "HSE-SAS 25L", "star": 5, "capacity": "25L", "power": 1420, "price": 15000, "savings": "29%", "image": "https://images.unsplash.com/photo-1585771724684-38269d6639fd?w=400&q=80"},
            {"brand": "Havells", "model": "Monza EC 25L", "star": 5, "capacity": "25L", "power": 1480, "price": 11000, "savings": "26%", "image": "https://images.unsplash.com/photo-1585771724684-38269d6639fd?w=400&q=80"}
        ]
    },
    "Dishwasher": {
        "icon": "🍽️",
        "typical_power": 1800,
        "alternatives": [
            {"brand": "Bosch", "model": "SMS66GI01I", "star": 4, "capacity": "12 Place", "power": 1300, "price": 45000, "savings": "28%", "image": "https://images.unsplash.com/photo-1585659722983-3a675dabf23d?w=400&q=80"},
            {"brand": "IFB", "model": "Neptune VX", "star": 4, "capacity": "12 Place", "power": 1350, "price": 38000, "savings": "25%", "image": "https://images.unsplash.com/photo-1585659722983-3a675dabf23d?w=400&q=80"},
            {"brand": "Voltas Beko", "model": "DF14S", "star": 4, "capacity": "14 Place", "power": 1320, "price": 35000, "savings": "27%", "image": "https://images.unsplash.com/photo-1585659722983-3a675dabf23d?w=400&q=80"},
            {"brand": "Faber", "model": "FFSD 8PR 14S", "star": 4, "capacity": "14 Place", "power": 1340, "price": 40000, "savings": "26%", "image": "https://images.unsplash.com/photo-1585659722983-3a675dabf23d?w=400&q=80"}
        ]
    },
    "Microwave": {
        "icon": "🔥",
        "typical_power": 1200,
        "alternatives": [
            {"brand": "Samsung", "model": "MC28H5025VK", "star": 4, "capacity": "28L", "power": 900, "price": 14000, "savings": "25%", "image": "https://images.unsplash.com/photo-1585659722983-3a675dabf23d?w=400&q=80"},
            {"brand": "IFB", "model": "30SC4", "star": 4, "capacity": "30L", "power": 920, "price": 15000, "savings": "23%", "image": "https://images.unsplash.com/photo-1585659722983-3a675dabf23d?w=400&q=80"},
            {"brand": "LG", "model": "MC2846BG", "star": 4, "capacity": "28L", "power": 910, "price": 13500, "savings": "24%", "image": "https://images.unsplash.com/photo-1585659722983-3a675dabf23d?w=400&q=80"},
            {"brand": "Whirlpool", "model": "MAGICOOK 30L", "star": 4, "capacity": "30L", "power": 930, "price": 14500, "savings": "22%", "image": "https://images.unsplash.com/photo-1585659722983-3a675dabf23d?w=400&q=80"}
        ]
    },
    "Fan": {
        "icon": "🌀",
        "typical_power": 75,
        "alternatives": [
            {"brand": "Atomberg", "model": "Efficio", "star": 5, "capacity": "1200mm", "power": 28, "price": 3500, "savings": "63%", "image": "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400&q=80"},
            {"brand": "Gorilla", "model": "Efficio Plus", "star": 5, "capacity": "1200mm", "power": 30, "price": 3200, "savings": "60%", "image": "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400&q=80"},
            {"brand": "Orient", "model": "Aeroquiet", "star": 5, "capacity": "1200mm", "power": 32, "price": 3800, "savings": "57%", "image": "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400&q=80"},
            {"brand": "Havells", "model": "Stealth Air", "star": 5, "capacity": "1200mm", "power": 35, "price": 4000, "savings": "53%", "image": "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400&q=80"}
        ]
    },
    "Lights": {
        "icon": "💡",
        "typical_power": 60,
        "alternatives": [
            {"brand": "Philips", "model": "LED 9W", "star": 5, "capacity": "9W", "power": 9, "price": 200, "savings": "85%", "image": "https://images.unsplash.com/photo-1513506003901-1e6a229e2d15?w=400&q=80"},
            {"brand": "Syska", "model": "LED 9W", "star": 5, "capacity": "9W", "power": 9, "price": 150, "savings": "85%", "image": "https://images.unsplash.com/photo-1513506003901-1e6a229e2d15?w=400&q=80"},
            {"brand": "Wipro", "model": "LED 9W", "star": 5, "capacity": "9W", "power": 9, "price": 180, "savings": "85%", "image": "https://images.unsplash.com/photo-1513506003901-1e6a229e2d15?w=400&q=80"},
            {"brand": "Bajaj", "model": "LED 9W", "star": 5, "capacity": "9W", "power": 9, "price": 160, "savings": "85%", "image": "https://images.unsplash.com/photo-1513506003901-1e6a229e2d15?w=400&q=80"}
        ]
    }
}

# Page config
st.set_page_config(
    page_title="AI Energy Optimizer - User Input",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    }
    
    .dashboard-header {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        padding: 40px;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    }
    
    .appliance-card {
        background: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        margin: 15px 0;
        border-left: 5px solid #10b981;
    }
    
    .comparison-card {
        background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
        padding: 25px;
        border-radius: 15px;
        margin: 15px 0;
        border: 2px solid #10b981;
    }
    
    .savings-badge {
        background: #10b981;
        color: white;
        padding: 5px 15px;
        border-radius: 20px;
        font-weight: 600;
        display: inline-block;
    }
    
    .stButton>button {
        background: linear-gradient(90deg, #10b981 0%, #059669 100%);
        color: white;
        border: none;
        padding: 15px 30px;
        border-radius: 30px;
        font-weight: 600;
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "appliance_data" not in st.session_state:
    st.session_state.appliance_data = {}
if "show_results" not in st.session_state:
    st.session_state.show_results = False

# Header
st.markdown("""
<div class="dashboard-header">
    <h1 style="font-size: 3rem; margin-bottom: 10px;">⚡ Smart Energy Optimizer</h1>
    <p style="font-size: 1.3rem; margin-top: 10px; opacity: 0.95;">
        Tell us what you use, we'll help you save!
    </p>
    <p style="font-size: 1rem; opacity: 0.85; margin-top: 15px;">
        🔌 Input Your Appliances • 📊 Get Analysis • 💰 Save Money
    </p>
</div>
""", unsafe_allow_html=True)

# Sidebar - User Input
with st.sidebar:
    st.markdown("## 🔌 Your Appliances")
    st.markdown("Select and configure your appliances:")
    
    # Appliance list
    appliance_options = list(APPLIANCE_DATABASE.keys())
    
    selected_appliances = st.multiselect(
        "Choose appliances you use:",
        appliance_options,
        help="Select all appliances in your home"
    )
    
    st.markdown("---")
    
    # Dynamic input fields for selected appliances
    appliance_data = {}
    
    for appliance in selected_appliances:
        icon = APPLIANCE_DATABASE[appliance]["icon"]
        typical_power = APPLIANCE_DATABASE[appliance]["typical_power"]
        
        with st.expander(f"{icon} {appliance}", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                power = st.number_input(
                    "Power (Watts)",
                    min_value=1,
                    value=typical_power,
                    step=10,
                    key=f"{appliance}_power",
                    help="Check appliance label for power rating"
                )
                
                hours = st.slider(
                    "Hours/Day",
                    0.0, 24.0, 8.0,
                    step=0.5,
                    key=f"{appliance}_hours"
                )
            
            with col2:
                quantity = st.number_input(
                    "Quantity",
                    min_value=1,
                    value=1,
                    key=f"{appliance}_quantity"
                )
                
                # Optional: Brand/Model
                current_brand = st.text_input(
                    "Brand (optional)",
                    key=f"{appliance}_brand",
                    placeholder="e.g., Samsung"
                )
            
            appliance_data[appliance] = {
                "power_watts": power,
                "hours_per_day": hours,
                "quantity": quantity,
                "current_brand": current_brand if current_brand else "Generic"
            }
    
    st.markdown("---")
    
    # Electricity rate
    st.markdown("### 💰 Electricity Rate")
    rate_per_kwh = st.number_input(
        "Rate (₹/kWh)",
        min_value=0.0,
        value=10.0,
        step=0.5,
        help="Check your electricity bill"
    )
    
    st.markdown("---")
    
    # Generate button
    if st.button("🚀 Generate Optimization Plan", use_container_width=True):
        if not selected_appliances:
            st.error("⚠️ Please select at least one appliance!")
        else:
            st.session_state.appliance_data = appliance_data
            st.session_state.rate_per_kwh = rate_per_kwh
            st.session_state.show_results = True
            st.rerun()

# Main content
if st.session_state.show_results and st.session_state.appliance_data:
    appliance_data = st.session_state.appliance_data
    rate_per_kwh = st.session_state.rate_per_kwh
    
    # Calculate current consumption
    total_daily_kwh = 0
    total_monthly_cost = 0
    appliance_consumption = []
    
    for appliance, data in appliance_data.items():
        daily_kwh = (data["power_watts"] * data["hours_per_day"] * data["quantity"]) / 1000
        monthly_kwh = daily_kwh * 30
        monthly_cost = monthly_kwh * rate_per_kwh
        
        total_daily_kwh += daily_kwh
        total_monthly_cost += monthly_cost
        
        appliance_consumption.append({
            "appliance": appliance,
            "daily_kwh": daily_kwh,
            "monthly_kwh": monthly_kwh,
            "monthly_cost": monthly_cost,
            "power_watts": data["power_watts"],
            "quantity": data["quantity"]
        })
    
    # Summary metrics
    st.markdown("### 📊 Your Current Energy Usage")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Daily Consumption", f"{total_daily_kwh:.2f} kWh")
    with col2:
        st.metric("Monthly Consumption", f"{total_daily_kwh * 30:.2f} kWh")
    with col3:
        st.metric("Monthly Cost", f"₹{total_monthly_cost:.0f}")
    with col4:
        st.metric("Yearly Cost", f"₹{total_monthly_cost * 12:.0f}")
    
    st.markdown("---")
    
    # Consumption breakdown
    st.markdown("### 🔌 Appliance-wise Breakdown")
    
    df = pd.DataFrame(appliance_consumption)
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.bar(
            df,
            x='appliance',
            y='monthly_cost',
            title='Monthly Cost by Appliance',
            color='monthly_cost',
            color_continuous_scale='Greens'
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.pie(
            df,
            values='monthly_kwh',
            names='appliance',
            title='Energy Consumption Distribution'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Recommendations
    st.markdown("### 💡 Smart Recommendations - Save Money!")
    
    total_potential_savings = 0
    
    for appliance, data in appliance_data.items():
        if appliance in APPLIANCE_DATABASE:
            alternatives = APPLIANCE_DATABASE[appliance]["alternatives"]
            current_power = data["power_watts"]
            hours = data["hours_per_day"]
            quantity = data["quantity"]
            
            # Calculate current cost
            current_daily_kwh = (current_power * hours * quantity) / 1000
            current_monthly_cost = current_daily_kwh * 30 * rate_per_kwh
            
            # Find best alternative
            best_alt = min(alternatives, key=lambda x: x["power"])
            
            # Calculate savings
            new_daily_kwh = (best_alt["power"] * hours * quantity) / 1000
            new_monthly_cost = new_daily_kwh * 30 * rate_per_kwh
            monthly_savings = current_monthly_cost - new_monthly_cost
            savings_percent = (monthly_savings / current_monthly_cost) * 100 if current_monthly_cost > 0 else 0
            
            total_potential_savings += monthly_savings
            
            # Display recommendation
            icon = APPLIANCE_DATABASE[appliance]["icon"]
            
            with st.expander(f"{icon} {appliance} - Save ₹{monthly_savings:.0f}/month ({savings_percent:.0f}%)", expanded=True):
                col1, col2, col3 = st.columns([2, 1, 2])
                
                with col1:
                    st.markdown("#### 📍 Your Current Setup")
                    st.write(f"**Brand:** {data['current_brand']}")
                    st.write(f"**Power:** {current_power}W")
                    st.write(f"**Usage:** {hours}hrs/day × {quantity} unit(s)")
                    st.write(f"**Monthly Cost:** ₹{current_monthly_cost:.0f}")
                
                with col2:
                    st.markdown("#### →")
                    st.markdown(f"""
                    <div style="text-align: center; padding: 20px;">
                        <div class="savings-badge">Save {savings_percent:.0f}%</div>
                        <p style="margin-top: 10px; font-size: 14px;">₹{monthly_savings:.0f}/month</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col3:
                    st.markdown("#### ⭐ Recommended")
                    st.write(f"**Brand:** {best_alt['brand']} {best_alt['model']}")
                    st.write(f"**Rating:** {'⭐' * best_alt['star']} ({best_alt['star']} Star)")
                    st.write(f"**Power:** {best_alt['power']}W (saves {current_power - best_alt['power']}W)")
                    st.write(f"**Price:** ₹{best_alt['price']:,}")
                    st.write(f"**New Monthly Cost:** ₹{new_monthly_cost:.0f}")
                
                # Show more alternatives
                st.markdown("##### Other Options:")
                alt_cols = st.columns(len(alternatives))
                for idx, alt in enumerate(alternatives):
                    with alt_cols[idx]:
                        alt_daily_kwh = (alt["power"] * hours * quantity) / 1000
                        alt_monthly_cost = alt_daily_kwh * 30 * rate_per_kwh
                        alt_savings = current_monthly_cost - alt_monthly_cost
                        
                        st.markdown(f"""
                        <div style="background: white; padding: 15px; border-radius: 10px; border: 1px solid #e5e7eb;">
                            <p style="font-weight: 600; color: #10b981;">{alt['brand']}</p>
                            <p style="font-size: 12px;">{alt['model']}</p>
                            <p style="font-size: 12px;">{'⭐' * alt['star']}</p>
                            <p style="font-size: 14px; font-weight: 600;">₹{alt['price']:,}</p>
                            <p style="font-size: 12px; color: #059669;">Save ₹{alt_savings:.0f}/mo</p>
                        </div>
                        """, unsafe_allow_html=True)
    
    # Total savings summary
    st.markdown("---")
    st.markdown("### 💰 Total Potential Savings")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Monthly Savings",
            f"₹{total_potential_savings:.0f}",
            delta=f"-{(total_potential_savings/total_monthly_cost)*100:.0f}%"
        )
    
    with col2:
        st.metric(
            "Yearly Savings",
            f"₹{total_potential_savings * 12:.0f}"
        )
    
    with col3:
        st.metric(
            "5-Year Savings",
            f"₹{total_potential_savings * 60:.0f}"
        )
    
    st.success(f"🎉 By upgrading to energy-efficient appliances, you can save ₹{total_potential_savings:.0f} every month!")
    
    # Export options
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Download report
        report_data = {
            "current_usage": appliance_consumption,
            "monthly_cost": total_monthly_cost,
            "potential_savings": total_potential_savings
        }
        st.download_button(
            "📄 Download Report",
            json.dumps(report_data, indent=2),
            f"energy_report_{datetime.now().strftime('%Y%m%d')}.json",
            "application/json"
        )
    
    with col2:
        # Email report
        if st.button("📧 Email Report"):
            email = st.text_input("Enter your email:")
            if email:
                try:
                    result = send_simple_email(report_data, email, "User")
                    if result["status"] == "success":
                        st.success("✅ Report sent!")
                    else:
                        st.error(f"❌ {result['message']}")
                except:
                    st.warning("⚠️ Email not configured. See simple_email.py")
    
    with col3:
        if st.button("🔄 Start Over"):
            st.session_state.show_results = False
            st.session_state.appliance_data = {}
            st.rerun()

else:
    # Welcome screen
    st.markdown("""
    <div style="text-align: center; padding: 60px 20px; background: white; border-radius: 20px; margin: 20px;">
        <img src="https://img.icons8.com/fluency/200/000000/energy-saving-bulb.png" width="150">
        <h2 style="color: #10b981; margin-top: 30px;">Welcome to Smart Energy Optimizer!</h2>
        <p style="font-size: 1.2rem; color: #666; margin-top: 20px;">
            👈 Select your appliances from the sidebar to get started
        </p>
        <p style="font-size: 1rem; color: #888; margin-top: 15px;">
            We'll analyze your energy usage and recommend better alternatives to save money!
        </p>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #888; padding: 20px;">
    <p>🎓 AI Energy Optimizer - Smart Recommendations for Smart Savings</p>
    <p style="font-size: 14px;">Input your appliances • Get personalized recommendations • Save money!</p>
</div>
""", unsafe_allow_html=True)
