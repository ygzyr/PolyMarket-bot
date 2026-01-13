#!/usr/bin/env python3
"""
Quick start script for the Polymarket Trading Bot.
Verifies configuration and launches the UI.
"""
import os
import sys
from pathlib import Path

def check_env_file():
    """Check if .env file exists and has required keys"""
    env_path = Path(".env")
    
    if not env_path.exists():
        print("❌ .env file not found!")
        print("📝 Please copy .env.example to .env and configure it:")
        print("   cp .env.example .env")
        print("   Then edit .env with your Polymarket credentials.")
        return False
    
    # Read .env and check for required variables
    with open(env_path, 'r') as f:
        content = f.read()
    
    required_vars = ['POLYMARKET_PRIVATE_KEY', 'MARKET_ID']
    missing_vars = []
    
    for var in required_vars:
        if f'{var}=your_' in content or f'{var}=' not in content:
            missing_vars.append(var)
    
    if missing_vars:
        print(f"⚠️  Missing configuration in .env file:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n📝 Please edit .env and add these values.")
        return False
    
    return True

def check_dependencies():
    """Check if required packages are installed"""
    try:
        import flask
        import dotenv
        import py_clob_client
        return True
    except ImportError as e:
        print(f"❌ Missing dependencies!")
        print(f"   Error: {e}")
        print("\n📦 Please install dependencies:")
        print("   pip install -r requirements.txt")
        return False

def main():
    print("""
    ╔════════════════════════════════════════╗
    ║   Polymarket Trading Bot - Launcher   ║
    ╚════════════════════════════════════════╝
    """)
    
    # Check dependencies
    print("🔍 Checking dependencies...")
    if not check_dependencies():
        sys.exit(1)
    print("✅ Dependencies OK")
    
    # Check .env file
    print("🔍 Checking configuration...")
    if not check_env_file():
        sys.exit(1)
    print("✅ Configuration OK")
    
    # Launch the UI
    print("\n🚀 Starting control panel...\n")
    
    # Change to the script directory
    os.chdir(Path(__file__).parent)
    
    # Import and run the Flask app
    from ui.app import app
    from bot.config import config
    
    port = config.FLASK_PORT
    print(f"🌐 Dashboard: http://localhost:{port}")
    print("⚠️  Remember: This bot trades with REAL money!")
    print("📊 Start with small amounts to test\n")
    
    app.run(host='0.0.0.0', port=port, debug=False)

if __name__ == "__main__":
    main()
