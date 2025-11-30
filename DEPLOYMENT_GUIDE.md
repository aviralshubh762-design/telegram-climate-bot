# 🚀 Telegram Climate Bot - Deployment Guide

## 🌍 Free Deployment Options

Your Telegram Climate Bot can be deployed for **free worldwide access** using these platforms:

---

## 1. 🚂 Railway (Recommended - Easiest)

### Features:
- ✅ **Free forever** (512MB RAM, 1GB storage)
- ✅ **24/7 uptime**
- ✅ **Global CDN**
- ✅ **Auto-scaling**
- ✅ **Custom domains**

### Deployment Steps:

1. **Create GitHub Repository:**
   - Go to [github.com](https://github.com) → New repository
   - Name: `telegram-climate-bot`
   - Upload all bot files

2. **Deploy on Railway:**
   - Go to [railway.app](https://railway.app)
   - Sign up/Login with GitHub
   - Click "Deploy from GitHub repo"
   - Select your repository
   - Add environment variables:
     ```
     TELEGRAM_BOT_TOKEN=your_bot_token_here
     OPENAI_API_KEY=your_openai_key_here
     BOT_OWNER_ID=your_telegram_user_id
     ```
   - Click "Deploy" (takes ~2 minutes)

3. **Your bot is live!** 🌍🤖

---

## 2. 🎨 Render (750 hours/month free)

### Features:
- ✅ **750 hours/month free**
- ✅ **Static sites + APIs**
- ✅ **PostgreSQL database**
- ✅ **Custom domains**

### Deployment Steps:

1. **Connect GitHub Repository**
2. **Choose "Web Service"**
3. **Runtime: Python 3**
4. **Build Command:** `pip install -r requirements.txt`
5. **Start Command:** `python telegram_climate_bot.py`
6. **Add environment variables**
7. **Deploy**

---

## 3. 🪶 Fly.io (Free tier available)

### Features:
- ✅ **Free tier** (3 shared CPUs, 256MB RAM)
- ✅ **Global edge network**
- ✅ **Persistent volumes**

### Deployment Steps:

1. **Install Fly CLI:** `curl -L https://fly.io/install.sh | sh`
2. **Login:** `fly auth login`
3. **Launch:** `fly launch`
4. **Set secrets:** `fly secrets set TELEGRAM_BOT_TOKEN=your_token`
5. **Deploy:** `fly deploy`

---

## 4. ☁️ Google Cloud Run (2M requests/month free)

### Features:
- ✅ **2 million requests/month free**
- ✅ **No cold starts**
- ✅ **Auto-scaling**

### Deployment Steps:

1. **Build container:** `gcloud builds submit --tag gcr.io/PROJECT-ID/telegram-bot`
2. **Deploy:** `gcloud run deploy --image gcr.io/PROJECT-ID/telegram-bot --platform managed`

---

## 🔧 Environment Variables Required

```bash
TELEGRAM_BOT_TOKEN=8012658698:AAGkSHehZGdRav16OCc9VcVNEuH2V4KRXi8
OPENAI_API_KEY=sk-or-v1-************************************c272
BOT_OWNER_ID=1889378736
```

---

## 📊 Bot Features

- **73 Climate Questions** - Comprehensive Q&A database
- **Carbon Footprint Calculator** - Interactive calculator
- **Climate Quiz** - 20 multiple-choice questions
- **Web Search** - Google search integration
- **OpenAI Integration** - Enhanced responses
- **24/7 Availability** - Always online

---

## 🆘 Troubleshooting

### Bot not responding?
- Check environment variables
- Verify bot token is correct
- Check Railway logs

### OpenAI not working?
- Verify API key format
- Check API quota
- Bot falls back to Q&A database

### Deployment failed?
- Check requirements.txt
- Verify Procfile syntax
- Check build logs

---

## 🎯 Quick Start

1. **Upload to GitHub**
2. **Deploy to Railway**
3. **Add environment variables**
4. **Bot goes live in 2 minutes!**

**Happy deploying! 🚀**
