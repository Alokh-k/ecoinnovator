# ⚡ Quick Setup - Get AI Analysis Working

## The Issue
You're seeing "0 Solar Panels Detected" because the Google Gemini API key is not configured. The app works, but AI analysis needs the API key.

## Solution (2 minutes)

### Step 1: Get FREE API Key
1. **Go to**: https://aistudio.google.com/app/apikey
2. **Sign in** with your Google account
3. **Click** "Create API Key"
4. **Copy** the key (looks like: `AIza...`)

### Step 2: Add to .env File

Open or create `.env` file in the project directory:

```bash
GEMINI_API_KEY=AIza...your-actual-key-here
```

**Example:**
```bash
GEMINI_API_KEY=AIzaSyD1234567890abcdefghijklmnopqrstuvwxyz
```

### Step 3: Set Up Virtual Environment (if not already done)

```bash
# Create virtual environment (if needed)
python3 -m venv .venv

# Activate it
source .venv/bin/activate  # macOS/Linux
# OR on Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 4: Restart Server

```bash
# Stop the server (Ctrl+C in terminal)
# Make sure venv is activated, then restart:
python app.py
```

### Step 5: Try Again!

Now when you analyze an area, you'll get real AI-powered solar panel detection!

## Why FREE?

- ✅ No credit card required
- ✅ 60 requests per minute
- ✅ 1,500 requests per day
- ✅ Perfect for testing and small projects

## Still Not Working?

1. Check `.env` file is in the same directory as `app.py`
2. Make sure there are no spaces around the `=` sign
3. Restart the server after editing `.env`
4. Check server logs for error messages

## Need Help?

The app will show a helpful message in the results if the API key is missing. Look for the warning message in the details section!

