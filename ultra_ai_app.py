"""
⚡ Ultra Smart AI Energy Optimizer - Next-Gen UI
------------------------------------------------
Advanced Animations + Interactive Features + AI Intelligence
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np
from ml_predictor import EnergyPredictor, calculate_peak_offpeak_cost, optimize_usage_schedule
import json

# Page config
st.set_page_config(
    page_title="⚡ Ultra Smart AI Energy Optimizer",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Ultra Advanced CSS with Enhanced Animations
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;900&family=JetBrains+Mono:wght@400;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Dark Mode with Particle Effect */
    .main {
        background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 50%, #0f1419 100%);
        color: #e2e8f0;
        position: relative;
        overflow-x: hidden;
    }
    
    /* Animated Background Particles */
    @keyframes float {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        50% { transform: translateY(-20px) rotate(180deg); }
    }
    
    /* Glassmorphism Cards with Glow */
    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(20px);
        border-radius: 24px;
        border: 1px solid rgba(59, 130, 246, 0.2);
        padding: 2rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37),
                    inset 0 0 20px rgba(59, 130, 246, 0.05);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    .glass-card::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: linear-gradient(45deg, transparent, rgba(59, 130, 246, 0.1), transparent);
        transform: rotate(45deg);
        animation: shine 3s infinite;
    }
    
    @keyframes shine {
        0% { transform: translateX(-100%) translateY(-100%) rotate(45deg); }
        100% { transform: translateX(100%) translateY(100%) rotate(45deg); }
    }
    
    .glass-card:hover {
        transform: translateY(-8px) scale(1.02);
        box-shadow: 0 20px 60px rgba(59, 130, 246, 0.3),
                    inset 0 0 30px rgba(59, 130, 246, 0.1);
        border-color: rgba(59, 130, 246, 0.5);
    }
    
    /* AI Insight Banner with Pulse */
    .ai-banner {
        background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 50%, #ec4899 100%);
        padding: 2rem;
        border-radius: 20px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 40px rgba(59, 130, 246, 0.4);
        animation: pulse-glow 3s ease-in-out infinite;
        position: relative;
        overflow: hidden;
    }
    
    .ai-banner::after {
        content: '';
        position: absolute;
        top: -50%;
        right: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
        animation: rotate 10s linear infinite;
    }
    
    @keyframes pulse-glow {
        0%, 100% { 
            box-shadow: 0 10px 40px rgba(59, 130, 246, 0.4);
            transform: scale(1);
        }
        50% { 
            box-shadow: 0 15px 60px rgba(59, 130, 246, 0.6);
            transform: scale(1.01);
        }
    }
    
    @keyframes rotate {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    
    /* Energy Score with 3D Effect */
    .energy-score {
        text-align: center;
        padding: 3rem;
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        border-radius: 50%;
        width: 220px;
        height: 220px;
        margin: 0 auto;
        display: flex;
        flex-direction: column;
        justify-content: center;
        box-shadow: 0 0 80px rgba(16, 185, 129, 0.6),
                    inset 0 0 40px rgba(255, 255, 255, 0.1);
        animation: rotate-3d 20s linear infinite;
        transform-style: preserve-3d;
        position: relative;
    }
    
    .energy-score::before {
        content: '';
        position: absolute;
        inset: -5px;
        border-radius: 50%;
        background: linear-gradient(45deg, #3b82f6, #10b981, #8b5cf6, #ec4899);
        z-index: -1;
        animation: rotate 4s linear infinite;
        opacity: 0.5;
        filter: blur(20px);
    }
    
    @keyframes rotate-3d {
        0% { transform: rotateY(0deg); }
        100% { transform: rotateY(360deg); }
    }
    
    /* Smart Cards with Hover Animation */
    .smart-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        padding: 2rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        margin-bottom: 1.5rem;
        position: relative;
        overflow: hidden;
    }
    
    .smart-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(59, 130, 246, 0.2), transparent);
        transition: left 0.5s;
    }
    
    .smart-card:hover::before {
        left: 100%;
    }
    
    .smart-card:hover {
        transform: translateY(-10px) scale(1.03);
        box-shadow: 0 20px 60px rgba(59, 130, 246, 0.3);
        border-color: #3b82f6;
    }
    
    /* Metric Cards with Neon Glow */
    .metric-glow {
        background: rgba(59, 130, 246, 0.1);
        border: 2px solid #3b82f6;
        border-radius: 16px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 0 30px rgba(59, 130, 246, 0.4),
                    inset 0 0 20px rgba(59, 130, 246, 0.1);
        animation: neon-pulse 2s ease-in-out infinite;
    }
    
    @keyframes neon-pulse {
        0%, 100% { 
            box-shadow: 0 0 30px rgba(59, 130, 246, 0.4),
                        inset 0 0 20px rgba(59, 130, 246, 0.1);
        }
        50% { 
            box-shadow: 0 0 50px rgba(59, 130, 246, 0.6),
                        inset 0 0 30px rgba(59, 130, 246, 0.2);
        }
    }
    
    /* Buttons with Ripple Effect */
    .stButton>button {
        background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
        color: white;
        border: none;
        padding: 1rem 2rem;
        border-radius: 16px;
        font-weight: 700;
        width: 100%;
        transition: all 0.3s ease;
        box-shadow: 0 4px 20px rgba(59, 130, 246, 0.4);
        position: relative;
        overflow: hidden;
    }
    
    .stButton>button::before {
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        width: 0;
        height: 0;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.3);
        transform: translate(-50%, -50%);
        transition: width 0.6s, height 0.6s;
    }
    
    .stButton>button:hover::before {
        width: 300px;
        height: 300px;
    }
    
    .stButton>button:hover {
        transform: translateY(-3px) scale(1.05);
        box-shadow: 0 8px 30px rgba(59, 130, 246, 0.6);
    }
    
    /* Progress Bar with Gradient */
    .progress-bar {
        height: 12px;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        overflow: hidden;
        position: relative;
    }
    
    .progress-fill {
        height: 100%;
        background: linear-gradient(90deg, #10b981 0%, #3b82f6 50%, #8b5cf6 100%);
        border-radius: 10px;
        transition: width 1s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    .progress-fill::after {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
        animation: shimmer 2s infinite;
    }
    
    @keyframes shimmer {
        to { left: 100%; }
    }
    
    /* Appliance Card with Slide Animation */
    .appliance-card {
        background: rgba(255, 255, 255, 0.04);
        border-radius: 20px;
        padding: 1.5rem;
        border-left: 5px solid #3b82f6;
        margin-bottom: 1rem;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
    }
    
    .appliance-card:hover {
        border-left-color: #10b981;
        transform: translateX(10px);
        background: rgba(255, 255, 255, 0.08);
        box-shadow: -5px 0 20px rgba(16, 185, 129, 0.3);
    }
    
    /* Impact Badge with Bounce */
    .impact-badge {
        display: inline-block;
        padding: 0.75rem 1.5rem;
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        border-radius: 25px;
        color: white;
        font-weight: 700;
        font-size: 1rem;
        box-shadow: 0 4px 20px rgba(16, 185, 129, 0.4);
        animation: bounce 2s ease-in-out infinite;
    }
    
    @keyframes bounce {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-10px); }
    }
    
    /* Alert with Blink */
    .alert-high {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        padding: 1.5rem;
        border-radius: 16px;
        color: white;
        margin: 1rem 0;
        animation: blink-alert 2s infinite;
        box-shadow: 0 0 30px rgba(239, 68, 68, 0.5);
    }
    
    @keyframes blink-alert {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.8; transform: scale(0.98); }
    }
    
    /* Stat Counter Animation */
    .stat-counter {
        font-size: 3rem;
        font-weight: 900;
        background: linear-gradient(135deg, #3b82f6, #10b981, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: gradient-shift 3s ease infinite;
        background-size: 200% 200%;
    }
    
    @keyframes gradient-shift {
        0%, 100% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
    }
    
    /* Loading Spinner */
    .loading-spinner {
        width: 50px;
        height: 50px;
        border: 5px solid rgba(59, 130, 246, 0.2);
        border-top-color: #3b82f6;
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }
    
    @keyframes spin {
        to { transform: rotate(360deg); }
    }
    
    /* Tooltip */
    .tooltip {
        position: relative;
        display: inline-block;
    }
    
    .tooltip:hover::after {
        content: attr(data-tooltip);
        position: absolute;
        bottom: 100%;
        left: 50%;
        transform: translateX(-50%);
        padding: 0.5rem 1rem;
        background: rgba(0, 0, 0, 0.9);
        color: white;
        border-radius: 8px;
        white-space: nowrap;
        font-size: 0.875rem;
        animation: fade-in 0.3s;
    }
    
    @keyframes fade-in {
        from { opacity: 0; transform: translateX(-50%) translateY(5px); }
        to { opacity: 1; transform: translateX(-50%) translateY(0); }
    }
    
    /* Custom Scrollbar */
    ::-webkit-scrollbar {
        width: 12px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
        border-radius: 10px;
        box-shadow: inset 0 0 10px rgba(0, 0, 0, 0.5);
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%);
    }
    
    /* Hide Streamlit Elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}
</style>
""", unsafe_allow_html=True)
