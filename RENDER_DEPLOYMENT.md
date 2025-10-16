# Deploy TechStore Chatbot to Render

This guide will help you deploy your TechStore chatbot application to Render.

## Prerequisites

1. A GitHub account
2. A Render account (sign up at https://render.com)
3. Your API keys ready:
   - OpenAI API Key
   - Tavily API Key (for web search)
   - LangChain API Key (for tracing)

## Step 1: Push Your Code to GitHub

1. **Initialize Git repository** (if not already done):
   ```bash
   git init
   git add .
   git commit -m "Initial commit - TechStore Chatbot"
   ```

2. **Create a new repository on GitHub**:
   - Go to https://github.com/new
   - Name it: `techstore-chatbot`
   - Don't initialize with README (you already have files)
   - Click "Create repository"

3. **Push your code**:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/techstore-chatbot.git
   git branch -M main
   git push -u origin main
   ```

## Step 2: Deploy on Render

### Option A: Deploy with Blueprint (Recommended)

1. **Go to Render Dashboard**: https://dashboard.render.com
2. **Click "New +" → "Blueprint"**
3. **Connect your GitHub repository**: `techstore-chatbot`
4. **Render will auto-detect** the `render.yaml` file
5. **Click "Apply"**

### Option B: Manual Deploy

1. **Go to Render Dashboard**: https://dashboard.render.com
2. **Click "New +" → "Web Service"**
3. **Connect your GitHub repository**: `techstore-chatbot`
4. **Configure the service**:
   - **Name**: `techstore-chatbot`
   - **Region**: Oregon (US West) or closest to you
   - **Branch**: `main`
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Plan**: Free (or paid for better performance)

## Step 3: Add Environment Variables

After creating the service, add these environment variables in Render:

1. Go to your service → **Environment** tab
2. Add the following variables:

| Key | Value |
|-----|-------|
| `OPENAI_API_KEY` | Your OpenAI API key (sk-proj-...) |
| `TAVILY_API_KEY` | Your Tavily API key |
| `LANGCHAIN_TRACING_V2` | `true` |
| `LANGCHAIN_ENDPOINT` | `https://api.smith.langchain.com` |
| `LANGCHAIN_API_KEY` | Your LangChain API key (lsv2_pt_...) |
| `PYTHON_VERSION` | `3.11.0` |

3. **Click "Save Changes"**

## Step 4: Deploy

1. Render will automatically build and deploy your app
2. Wait for the build to complete (5-10 minutes)
3. Once deployed, you'll see "Your service is live" with a URL

## Step 5: Test Your Deployment

1. Click the URL (e.g., `https://techstore-chatbot.onrender.com`)
2. Your TechStore website should load
3. Test the chatbot in the bottom-right corner

## Troubleshooting

### Build Fails
- Check the build logs in Render dashboard
- Ensure `requirements.txt` is correct
- Make sure Python version is 3.11+

### App Crashes on Start
- Check environment variables are set correctly
- View logs in Render dashboard → Logs tab
- Ensure all API keys are valid

### Chatbot Not Responding
- Check browser console for errors (F12)
- Verify environment variables include all API keys
- Check Render logs for backend errors

### ChromaDB Issues
Render's free tier has limited disk space. If you encounter ChromaDB issues:
- Consider upgrading to a paid plan
- Or use a different vector store (Pinecone, Weaviate)

## Free Tier Limitations

Render's free tier includes:
- **750 hours/month** of runtime
- **Spins down after 15 minutes** of inactivity (first request may be slow)
- **512 MB RAM**
- **Limited CPU**

For production use, consider:
- Upgrading to Starter plan ($7/month)
- Using Render's persistent disk for ChromaDB
- Setting up health checks to keep service awake

## Custom Domain (Optional)

1. Go to your service → **Settings** tab
2. Scroll to **Custom Domains**
3. Click "Add Custom Domain"
4. Follow instructions to configure DNS

## Updating Your App

After making changes:
```bash
git add .
git commit -m "Update description"
git push origin main
```

Render will automatically rebuild and redeploy!

## Support

- Render Docs: https://render.com/docs
- Render Community: https://community.render.com
- LangChain Docs: https://python.langchain.com

## Next Steps

- Set up monitoring with Render's built-in logs
- Enable LangSmith tracing to debug chatbot responses
- Add more products to your catalog
- Customize the UI/design
- Add user authentication (if needed)
