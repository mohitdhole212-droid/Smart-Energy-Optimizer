"""
app_with_demo.py
-----------------
FastAPI backend with DEMO MODE support
Use this for testing without Azure OpenAI configuration
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from datetime import datetime
import os

# Try to import real agents, fall back to demo mode
DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"

if not DEMO_MODE:
    try:
        from agent import run_agent, HomeProfile
        from email_agent import generate_email_and_send_async
        print("✅ Running in PRODUCTION mode with Azure OpenAI")
    except Exception as e:
        print(f"⚠️ Could not load Azure OpenAI agents: {e}")
        print("🔄 Falling back to DEMO mode")
        DEMO_MODE = True

if DEMO_MODE:
    from demo_mode import generate_demo_plan, generate_demo_email_response
    print("🎭 Running in DEMO mode (no Azure OpenAI required)")

# -------------------------------
# App Setup
# -------------------------------
app = FastAPI(
    title="Home Energy Saver API",
    version="3.0.0",
    description="AI-powered energy optimization with demo mode support"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------
# Pydantic Models
# -------------------------------
class OptimizeEnergyRequest(BaseModel):
    hh_size: int
    appliances_present: list[str]
    latitude: float = 18.6298
    longitude: float = 73.7997
    timezone: str = "Asia/Kolkata"
    rate_peak: float = 12.0
    rate_offpeak: float = 7.5
    tariff_peak_start: str = "18:00"
    tariff_peak_end: str = "22:00"

    model_config = {
        "json_schema_extra": {
            "example": {
                "hh_size": 4,
                "appliances_present": ["Air Conditioning", "Microwave", "Computer"],
                "latitude": 18.6298,
                "longitude": 73.7997,
                "timezone": "Asia/Kolkata",
                "rate_peak": 12.0,
                "rate_offpeak": 7.5,
                "tariff_peak_start": "18:00",
                "tariff_peak_end": "22:00"
            }
        }
    }


class EmailPlanRequest(BaseModel):
    plan_json: dict
    email: EmailStr
    name: str = "User"


# -------------------------------
# Routes
# -------------------------------
@app.get("/")
def index():
    mode = "DEMO" if DEMO_MODE else "PRODUCTION"
    return {
        "message": "Welcome to the Home Energy Saver API",
        "mode": mode,
        "routes": ["/optimize-energy", "/email-plan", "/health"],
        "docs": "/docs",
        "note": "Set DEMO_MODE=true environment variable to enable demo mode"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "mode": "DEMO" if DEMO_MODE else "PRODUCTION",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/optimize-energy", summary="Generate energy optimization plan", tags=["Agentic AI"])
def optimize_energy(req: OptimizeEnergyRequest):
    """
    Orchestrates the entire agent workflow and returns structured results.
    Works in both DEMO and PRODUCTION modes.
    """
    try:
        if DEMO_MODE:
            # Use demo mode
            return generate_demo_plan(
                hh_size=req.hh_size,
                appliances=req.appliances_present,
                latitude=req.latitude,
                longitude=req.longitude,
                timezone=req.timezone,
                rate_peak=req.rate_peak,
                rate_offpeak=req.rate_offpeak
            )
        else:
            # Use real AI agents
            profile = HomeProfile(**req.dict())
            return run_agent(profile)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent Error: {e}")


@app.post("/email-plan", summary="Format and send plan via email", tags=["Email"])
async def email_plan(req: EmailPlanRequest):
    """
    Uses the email agent to format and send a plan over email.
    In demo mode, returns a mock response.
    """
    try:
        if DEMO_MODE:
            return generate_demo_email_response(req.email)
        else:
            return await generate_email_and_send_async(req.plan_json, req.email, req.name)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Email Error: {e}")


# -------------------------------
# Local Run
# -------------------------------
if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "="*60)
    print("🚀 Starting AI Energy Optimizer API")
    print("="*60)
    print(f"Mode: {'🎭 DEMO' if DEMO_MODE else '✅ PRODUCTION'}")
    print(f"URL: http://localhost:8000")
    print(f"Docs: http://localhost:8000/docs")
    print("="*60 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
