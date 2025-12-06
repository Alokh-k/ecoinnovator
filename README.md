# 🌞 Solar Panel Detection System - 100% FREE VERSION

An AI-powered system that automatically analyzes satellite images to detect, classify, quantify, and explain solar panel installations. **Completely free - no paid APIs required!**

## ✨ Free Services Used

✅ **Leaflet.js** - Free, open-source mapping library (no API key)  
✅ **OpenStreetMap** - Free map tiles (no API key)  
✅ **Esri World Imagery** - Free satellite imagery (no API key)  
✅ **Google Gemini API** - FREE tier (60 requests/minute, 1500/day) - Optional but recommended  

## Features

✅ **Fetch**: Downloads satellite images using FREE Esri World Imagery  
✅ **Classify**: Uses AI (Google Gemini - FREE tier) to detect solar panels  
✅ **Quantify**: Estimates power capacity and system size  
✅ **Explain**: Provides detailed explanations with visual markers  
✅ **Store**: Saves all results in JSON files  

## Quick Start

### 1. Install Dependencies

First, create and activate a virtual environment (recommended):

```bash
# Create virtual environment (if not already created)
python3 -m venv .venv

# Activate virtual environment
# On macOS/Linux:
source .venv/bin/activate
# On Windows:
# .venv\Scripts\activate
```

Then install the required packages:

```bash
pip install -r requirements.txt
```

### 2. Set Up Google Gemini API Key (Optional but Recommended)

**Why?** For AI analysis. The FREE tier gives you:
- 60 requests per minute
- 1,500 requests per day
- No credit card required!

**Get your FREE key:**
1. Go to: https://aistudio.google.com/app/apikey
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy your key

**Add to `.env` file:**
```bash
GEMINI_API_KEY=your-gemini-api-key-here
```

**Note:** The app will work without the API key, but AI analysis won't function. You can still use the map interface!

### 3. Run the Server

Make sure your virtual environment is activated, then:

```bash
python app.py
```

The server will start on `http://localhost:5001`

### 4. Open in Browser

Navigate to `http://localhost:5001` and start analyzing!

## Usage

1. **Open the map** - You'll see an interactive map with satellite imagery
2. **Draw a selection box** - Click the rectangle tool (top-left), then click and drag on the map
3. **Move/resize** - Drag the box to move it, drag corners to resize
4. **Analyze** - Click "Analyze Selected Area"
5. **View results** - See panel count, power estimates, and locations marked on the map

## Cost Breakdown

| Service | Cost | Limits |
|---------|------|--------|
| Leaflet.js | **FREE** | Unlimited |
| OpenStreetMap | **FREE** | Unlimited |
| Esri World Imagery | **FREE** | Unlimited |
| Google Gemini API | **FREE** | 60 req/min, 1500/day |

**Total Cost: $0.00** 🎉

## Results Storage

All analysis results are automatically saved to the `results/` directory as JSON files with timestamps.

## Example Results Format

```json
{
  "panel_count": 3,
  "total_power": "15.5kW",
  "confidence": "High",
  "panels": [
    {
      "power": "5kW",
      "size": "Medium commercial",
      "location": "On the roof"
    }
  ],
  "panel_locations": [
    {"lat": 37.7749, "lng": -122.4194, "power": "5kW"}
  ]
}
```

## Troubleshooting

- **"command not found: python"**: Use `python3` instead of `python` on macOS/Linux
- **"No module named 'flask'"**: Make sure you've activated the virtual environment with `source .venv/bin/activate`
- **Map not loading**: Check your internet connection. Leaflet.js loads from CDN.
- **AI analysis fails**: Make sure GEMINI_API_KEY is set in `.env` file and restart the server
- **No satellite imagery**: Esri tiles should load automatically. Check browser console for errors.
- **Port already in use**: Change the port in `.env` file: `PORT=5002`

## Technology Stack

- **Frontend**: HTML, CSS, JavaScript, Leaflet.js
- **Backend**: Python Flask
- **APIs**: 
  - Esri World Imagery (FREE)
  - Google Gemini API (FREE tier)
  - OpenStreetMap Nominatim (FREE geocoding)

## License

MIT License - Feel free to use and modify!

## Credits

- **Leaflet.js** - https://leafletjs.com/
- **OpenStreetMap** - https://www.openstreetmap.org/
- **Esri** - https://www.esri.com/
- **Google Gemini** - https://ai.google.dev/
