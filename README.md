# 🌍 Telegram Climate Bot

A comprehensive Telegram bot that provides information about climate change, offers carbon footprint calculations, and includes interactive quizzes.

## 🤖 Features

- **Climate Q&A**: Answers questions about climate change, impacts, and solutions
- **Carbon Footprint Calculator**: Interactive calculator for personal emissions
- **Climate Quiz**: 20-question multiple choice quiz
- **Web Search**: Google search integration
- **OpenAI Integration**: Enhanced responses (optional)

## 🚀 Quick Deploy to Railway

### 1. Prerequisites
- Telegram bot token from [@BotFather](https://t.me/botfather)
- GitHub account
- Railway account ([railway.app](https://railway.app))

### 2. Setup Repository
```bash
# Initialize git repository
git init
git add .
git commit -m "Initial commit"

# Create GitHub repository and push
# (Follow GitHub's instructions)
```

### 3. Deploy to Railway
1. Go to [railway.app](https://railway.app)
2. Sign up/Login with GitHub
3. Click "Deploy from GitHub repo"
4. Select your repository
5. Add environment variables:
   - `TELEGRAM_BOT_TOKEN` = your bot token
   - `OPENAI_API_KEY` = your OpenAI key (optional)
   - `BOT_OWNER_ID` = your Telegram user ID (optional)
6. Click "Deploy"

## 📋 Commands

- `/start` - Welcome message and help
- `/help` - Show available commands
- `/carbon` - Start carbon footprint calculator
- `/quiz` - Take climate quiz
- `/search <query>` - Search the web
- `/climate <question>` - Ask climate questions

## 🛠️ Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your tokens

# Run bot
python telegram_climate_bot.py
```

## 📁 Project Structure

```
├── telegram_climate_bot.py  # Main bot file
├── climate_qa.py           # Q&A database
├── requirements.txt        # Python dependencies
├── Procfile               # Deployment config
├── deploy.py              # Deployment checker
└── DEPLOYMENT_GUIDE.md    # Deployment instructions
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test locally
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🌟 Support

If you find this bot helpful, please star the repository! ⭐

For issues or questions, open a GitHub issue.
