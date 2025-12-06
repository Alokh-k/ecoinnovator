# 🆓 FREE Setup Guide

## What's Free?

This app now uses **100% free services** - no paid APIs required!

### Free Services Used:

1. **Leaflet.js** - Interactive maps (FREE, no API key)
2. **OpenStreetMap** - Map tiles (FREE, no API key)  
3. **Esri World Imagery** - Satellite imagery (FREE, no API key)
4. **Google Gemini API** - AI analysis (FREE tier: 60 req/min, 1500/day)

## Quick Setup (2 Steps)

### Step 1: Install Dependencies

First, create and activate a virtual environment:

```bash
# Create virtual environment
python3 -m venv .venv

# Activate it
source .venv/bin/activate  # macOS/Linux
# OR on Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Get FREE Google Gemini API Key (Optional)

**Why?** For AI-powered solar panel detection.

**Get it FREE:**
1. Visit: https://aistudio.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key

**Add to `.env` file:**
```bash
GEMINI_API_KEY=your-key-here
```

**That's it!** No credit card, no payment required.

### Step 3: Run

Make sure your virtual environment is activated, then:

```bash
python app.py
```

Open `http://localhost:5001` in your browser.

## Free Tier Limits

- **Google Gemini**: 60 requests/minute, 1,500 requests/day
- **Everything else**: Unlimited!

## What If I Don't Set the API Key?

The app will still work! You can:
- ✅ View the interactive map
- ✅ Draw selection boxes
- ✅ See satellite imagery

But AI analysis won't work. You'll need the Gemini API key for that.

## Cost Comparison

| Old Version | New Version |
|------------|------------|
| Google Maps API ($200/month credit) | **FREE** (Leaflet + OSM) |
| OpenAI GPT-4 ($0.01-0.03 per image) | **FREE** (Gemini free tier) |
| **Total: ~$5-50/month** | **Total: $0/month** 🎉 |

## Need Help?

Check the main README.md for detailed instructions.

