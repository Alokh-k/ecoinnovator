# 🔑 How to Get Your API Keys

## Google Maps API Key (Required)

### Step-by-Step Instructions:

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/google/maps-apis
   - Sign in with your Google account

2. **Create or Select a Project**
   - Click the project dropdown at the top
   - Click "New Project" or select an existing one
   - Give it a name (e.g., "Solar Panel Detection")

3. **Enable Required APIs**
   - Go to "APIs & Services" → "Library"
   - Search for "Maps Static API" and click "Enable"
   - Search for "Geocoding API" and click "Enable"

4. **Create API Key**
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "API Key"
   - Copy your API key (it will look like: `AIzaSy...`)

5. **Optional: Restrict API Key** (Recommended for production)
   - Click on your API key to edit it
   - Under "API restrictions", select "Restrict key"
   - Choose: Maps Static API and Geocoding API
   - Save

**💰 Cost**: Google Maps API has a $200/month free credit, which is usually enough for testing and small projects.

---

## OpenAI API Key (Required)

### Step-by-Step Instructions:

1. **Go to OpenAI Platform**
   - Visit: https://platform.openai.com/api-keys
   - Sign in or create an account

2. **Create API Key**
   - Click "Create new secret key"
   - Give it a name (e.g., "Solar Panel Detection")
   - Copy your API key immediately (you won't be able to see it again!)

**💰 Cost**: OpenAI charges per API call. Check pricing at: https://openai.com/pricing
- GPT-4 Vision API: ~$0.01-0.03 per image analysis

---

## After Getting Your Keys

1. **Edit the `.env` file** in this directory
2. **Replace the placeholder values** with your actual API keys:
   ```
   GOOGLE_MAPS_API_KEY=AIzaSy...your-actual-key-here
   OPENAI_API_KEY=sk-...your-actual-key-here
   ```
3. **Save the file**
4. **Restart the server** (the server will automatically reload if using the setup script)

---

## Quick Test

Once you've added your keys, try analyzing a location:
- Address: `1600 Amphitheatre Parkway, Mountain View, CA`
- The system will fetch a satellite image and analyze it!

