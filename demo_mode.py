"""
Demo Mode - Test the application without Azure OpenAI
------------------------------------------------------
This module provides mock responses for testing the UI without API calls
"""

import random
from datetime import datetime, timedelta

def generate_demo_plan(hh_size, appliances, latitude, longitude, timezone, rate_peak, rate_offpeak):
    """Generate a realistic demo optimization plan"""
    
    # Mock weather data
    tomorrow = (datetime.now() + timedelta(days=1)).date()
    temp_high = random.uniform(25, 35)
    temp_low = random.uniform(15, 25)
    conditions = ["Clear", "Partly Cloudy", "Cloudy", "Rain"]
    condition = random.choice(conditions)
    
    weather = {
        "date": tomorrow.isoformat(),
        "temp_high": round(temp_high, 1),
        "temp_low": round(temp_low, 1),
        "condition": condition
    }
    
    # Generate recommendations for each appliance
    actions = []
    
    recommendations_map = {
        "Air Conditioning": [
            "Set to 24°C and use only during peak heat hours (1PM-5PM)",
            "Use fan mode when temperature is below 28°C",
            "Enable timer to turn off 30 minutes before leaving home"
        ],
        "Washing Machine": [
            "Run during off-peak hours (8PM-10PM) with full loads only",
            "Use cold water wash to save heating energy",
            "Schedule for early morning (6AM-8AM) when rates are lower"
        ],
        "Dishwasher": [
            "Run on eco mode during off-peak hours (9PM-11PM)",
            "Wait until fully loaded before running",
            "Use air-dry setting instead of heated dry"
        ],
        "Microwave": [
            "Limit use to 10-15 minutes during off-peak hours",
            "Use for reheating only, cook on stove when possible",
            "Defrost food naturally instead of using microwave"
        ],
        "Computer": [
            "Enable power-saving mode when idle for 10+ minutes",
            "Schedule active use for 3-4 hours during off-peak",
            "Turn off monitor when not in use, use sleep mode"
        ],
        "Refrigerator": [
            "Set temperature to 3-4°C (optimal efficiency)",
            "Avoid opening frequently, organize for quick access",
            "Clean coils monthly for better efficiency"
        ],
        "Oven": [
            "Use during off-peak hours for meal prep",
            "Batch cook multiple items to maximize efficiency",
            "Use convection mode which is 20% more efficient"
        ],
        "Heater": [
            "Set to 20°C and use only in occupied rooms",
            "Use timer to turn off 1 hour before bedtime",
            "Close doors and windows to retain heat"
        ],
        "TV": [
            "Enable eco mode and reduce brightness by 30%",
            "Turn off completely instead of standby mode",
            "Limit viewing to 3-4 hours during off-peak"
        ],
        "Lights": [
            "Switch to LED bulbs (75% energy savings)",
            "Use natural light during daytime",
            "Install motion sensors in low-traffic areas"
        ]
    }
    
    total_kwh = 0
    total_cost = 0
    
    for appliance in appliances:
        if appliance in recommendations_map:
            # Calculate realistic savings based on appliance type
            base_kwh = {
                "Air Conditioning": random.uniform(1.5, 3.0),
                "Washing Machine": random.uniform(0.3, 0.6),
                "Dishwasher": random.uniform(0.2, 0.5),
                "Microwave": random.uniform(0.1, 0.3),
                "Computer": random.uniform(0.3, 0.7),
                "Refrigerator": random.uniform(0.5, 1.0),
                "Oven": random.uniform(0.4, 0.8),
                "Heater": random.uniform(1.0, 2.5),
                "TV": random.uniform(0.2, 0.4),
                "Lights": random.uniform(0.3, 0.6)
            }
            
            kwh_saving = base_kwh.get(appliance, 0.5) * (hh_size / 4)  # Scale by household size
            cost_saving = kwh_saving * ((rate_peak + rate_offpeak) / 2)
            
            total_kwh += kwh_saving
            total_cost += cost_saving
            
            actions.append({
                "appliance": appliance,
                "recommendation": random.choice(recommendations_map[appliance]),
                "estimated_kwh_saving": round(kwh_saving, 2),
                "estimated_cost_saving": round(cost_saving, 2),
                "currency": "INR"
            })
    
    # Generate summary based on weather
    if temp_high > 32:
        weather_context = "hot weather"
        tip = "Focus on AC optimization"
    elif temp_high < 20:
        weather_context = "cool weather"
        tip = "Reduce AC usage, optimize heating"
    else:
        weather_context = "moderate weather"
        tip = "Great opportunity for natural ventilation"
    
    summary = (
        f"Tomorrow will have {weather_context} with temperatures between "
        f"{weather['temp_low']}°C and {weather['temp_high']}°C. "
        f"{tip}. Potential savings: {round(total_kwh, 2)} kWh (₹{round(total_cost, 2)})"
    )
    
    # Generate forecasts
    forecasts = []
    for appliance in appliances:
        base_consumption = {
            "Air Conditioning": random.uniform(8, 15),
            "Washing Machine": random.uniform(1, 3),
            "Dishwasher": random.uniform(1, 2),
            "Microwave": random.uniform(0.5, 1.5),
            "Computer": random.uniform(2, 5),
            "Refrigerator": random.uniform(3, 6),
            "Oven": random.uniform(2, 4),
            "Heater": random.uniform(5, 12),
            "TV": random.uniform(1, 3),
            "Lights": random.uniform(1, 3)
        }
        
        predicted = base_consumption.get(appliance, 2.0) * (hh_size / 4)
        
        forecasts.append({
            "appliance": appliance,
            "date": tomorrow.isoformat(),
            "predicted_kwh": round(predicted, 2),
            "ci_lower": round(predicted * 0.8, 2),
            "ci_upper": round(predicted * 1.2, 2)
        })
    
    return {
        "weather": weather,
        "summary": summary,
        "actions": actions,
        "forecasts": forecasts,
        "plan": {
            "summary": summary,
            "actions": actions
        }
    }


def generate_demo_email_response(email):
    """Generate demo email response"""
    return {
        "status": "sent (demo mode)",
        "email": email,
        "message": "In demo mode, email is not actually sent. Configure Azure OpenAI for full functionality."
    }


if __name__ == "__main__":
    # Test demo plan generation
    import json
    
    plan = generate_demo_plan(
        hh_size=4,
        appliances=["Air Conditioning", "Washing Machine", "Computer"],
        latitude=18.6298,
        longitude=73.7997,
        timezone="Asia/Kolkata",
        rate_peak=12.0,
        rate_offpeak=7.5
    )
    
    print(json.dumps(plan, indent=2))
