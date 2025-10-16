# Quick Start: Deploy to Render in 5 Minutes

## What I Created For You

✅ **render.yaml** - Render configuration file (auto-deploy)
✅ **requirements.txt** - Added gunicorn for production
✅ **.gitignore** - Prevent committing sensitive files
✅ **RENDER_DEPLOYMENT.md** - Complete deployment guide

## Quick Deploy Steps

### 1. Push to GitHub (2 minutes)


### 2. Deploy on Render (3 minutes)

1. Go to https://dashboard.render.com
2. Click **"New +" → "Blueprint"**
3. Connect your GitHub repo: `techstore-chatbot`
4. Render detects `render.yaml` automatically
5. **Add Environment Variables**:

6. Click **"Apply"**

### 3. Done!

Wait 5-10 minutes for build to complete. Your app will be live at:
`https://techstore-chatbot.onrender.com`

## Important Notes

- **Free Tier**: App sleeps after 15 min of inactivity (first load may be slow)
- **Auto-Deploy**: Push to GitHub = automatic redeploy on Render
- **Logs**: View in Render Dashboard → Your Service → Logs

## Need Help?

Read the full guide: `RENDER_DEPLOYMENT.md`

## API Keys You Need

Make sure you have:
- ✅ OpenAI API Key (for ChatGPT)
- ✅ Tavily API Key (for web search)
- ✅ LangChain API Key (for tracing/debugging)

That's it! 🚀
