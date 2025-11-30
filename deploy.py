#!/usr/bin/env python3
"""
Simple deployment helper for Telegram Climate Bot
Run this script to check if your bot is ready for deployment
"""

import os
import sys
from dotenv import load_dotenv

def check_requirements():
    """Check if all requirements are met for deployment"""
    print("🔍 Checking deployment requirements...")

    # Check if .env file exists
    if not os.path.exists('.env'):
        print("❌ .env file not found!")
        print("   Please create .env file with your bot token")
        return False

    # Load environment variables
    load_dotenv()

    # Check bot token
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not token:
        print("❌ TELEGRAM_BOT_TOKEN not found in .env file!")
        print("   Get your token from @BotFather on Telegram")
        return False

    if len(token) < 45:
        print("❌ TELEGRAM_BOT_TOKEN looks invalid (too short)")
        return False

    print("✅ Bot token found and looks valid")

    # Check required files
    required_files = [
        'telegram_climate_bot.py',
        'climate_qa.py',
        'requirements.txt'
    ]

    for file in required_files:
        if not os.path.exists(file):
            print(f"❌ Required file missing: {file}")
            return False
        print(f"✅ {file} found")

    # Check if we can import the bot
    try:
        import telegram_climate_bot
        print("✅ Bot module imports successfully")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

    print("\n🎉 All checks passed! Your bot is ready for deployment.")
    print("\n📋 Next steps:")
    print("1. Push your code to GitHub")
    print("2. Go to https://railway.app")
    print("3. Click 'Deploy from GitHub repo'")
    print("4. Set environment variables in Railway dashboard")
    print("5. Deploy!")

    return True

def create_env_template():
    """Create .env template if it doesn't exist"""
    if os.path.exists('.env'):
        print("⚠️  .env file already exists")
        return

    template = """# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN=your_bot_token_here

# Optional: OpenAI API for enhanced responses
OPENAI_API_KEY=your_openai_key_here

# Optional: Restrict OpenAI commands to specific user
BOT_OWNER_ID=your_telegram_user_id_here
"""

    with open('.env', 'w') as f:
        f.write(template)

    print("✅ Created .env template file")
    print("   Please edit it with your actual tokens!")

if __name__ == "__main__":
    print("🤖 Telegram Climate Bot Deployment Checker")
    print("=" * 50)

    if len(sys.argv) > 1 and sys.argv[1] == "--create-env":
        create_env_template()
    else:
        success = check_requirements()
        if not success:
            print("\n💡 To create a .env template, run: python deploy.py --create-env")
        sys.exit(0 if success else 1)
