"""
Test Demo Mode - Verify everything works
-----------------------------------------
Run this to test the demo mode functionality
"""

import sys
import json

def test_demo_mode():
    """Test demo mode functionality"""
    print("🧪 Testing Demo Mode...")
    print("=" * 60)
    
    try:
        from demo_mode import generate_demo_plan, generate_demo_email_response
        print("✅ Demo mode module imported successfully")
    except Exception as e:
        print(f"❌ Failed to import demo mode: {e}")
        return False
    
    # Test plan generation
    print("\n📊 Testing plan generation...")
    try:
        plan = generate_demo_plan(
            hh_size=4,
            appliances=["Air Conditioning", "Washing Machine", "Computer"],
            latitude=18.6298,
            longitude=73.7997,
            timezone="Asia/Kolkata",
            rate_peak=12.0,
            rate_offpeak=7.5
        )
        
        # Verify plan structure
        assert "weather" in plan, "Missing weather data"
        assert "summary" in plan, "Missing summary"
        assert "actions" in plan, "Missing actions"
        assert "forecasts" in plan, "Missing forecasts"
        
        print(f"✅ Generated plan with {len(plan['actions'])} recommendations")
        print(f"   Weather: {plan['weather']['temp_high']}°C")
        print(f"   Appliances: {len(plan['forecasts'])}")
        
    except Exception as e:
        print(f"❌ Plan generation failed: {e}")
        return False
    
    # Test email response
    print("\n📧 Testing email response...")
    try:
        email_response = generate_demo_email_response("test@example.com")
        assert "status" in email_response, "Missing status"
        assert "email" in email_response, "Missing email"
        print(f"✅ Email response generated: {email_response['status']}")
    except Exception as e:
        print(f"❌ Email response failed: {e}")
        return False
    
    # Display sample plan
    print("\n📋 Sample Plan Output:")
    print("-" * 60)
    print(json.dumps(plan, indent=2)[:500] + "...")
    
    print("\n" + "=" * 60)
    print("✅ All tests passed!")
    print("\nYou can now run:")
    print("  python app_with_demo.py")
    print("  streamlit run enhanced_streamlit_app.py")
    return True


def test_dependencies():
    """Test if all required dependencies are installed"""
    print("\n🔍 Checking dependencies...")
    print("=" * 60)
    
    required = [
        "fastapi",
        "uvicorn",
        "streamlit",
        "plotly",
        "pandas",
        "requests",
        "pydantic"
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - NOT INSTALLED")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️ Missing packages: {', '.join(missing)}")
        print("\nInstall with:")
        print(f"  pip install {' '.join(missing)}")
        return False
    
    print("\n✅ All dependencies installed!")
    return True


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("  AI Energy Optimizer - Demo Mode Test")
    print("=" * 60)
    
    # Test dependencies
    if not test_dependencies():
        print("\n❌ Please install missing dependencies first")
        sys.exit(1)
    
    # Test demo mode
    if not test_demo_mode():
        print("\n❌ Demo mode tests failed")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("🎉 Everything is working correctly!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Run: python app_with_demo.py")
    print("2. In another terminal: streamlit run enhanced_streamlit_app.py")
    print("3. Open: http://localhost:8501")
    print("\nHappy energy saving! ⚡💚")


if __name__ == "__main__":
    main()
