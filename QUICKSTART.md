# Quick Start Guide - EcoInnovators Solar Panel Detection

## 🚀 5-Minute Setup

### 1. Get API Key (FREE, 2 minutes)
1. Visit: https://aistudio.google.com/app/apikey
2. Click "Create API Key"
3. Copy your key

### 2. Setup Environment (2 minutes)
```bash
# Navigate to project
cd ecoinnovator

# Create .env file
echo "GEMINI_API_KEY=your-key-here" > .env
# ☝️ Replace 'your-key-here' with your actual API key

# Install dependencies
pip3 install -r requirements.txt
```

###3. Prepare Input (1 minute)
Create `input.xlsx` with three columns:

| sample_id | latitude  | longitude |
|-----------|-----------|-----------|
| 1         | 12.9716   | 77.5946   |
| 2         | 28.6139   | 77.2090   |

Or use provided sample:
```bash
python3 convert_sample.py  # Converts sample_input.csv to .xlsx
```

### 4. Run Detection! (< 1 minute per sample)
```bash
python3 inference_pipeline.py \
  --input sample_input.xlsx \
  --output results/
```

### 5. Check Results
```bash
# View summary
cat results/summary_report.txt

# View predictions
cat results/predictions.json

# View overlays
open results/Artefacts/
```

---

## ✅ What You Get

Each detected location produces:
- ✅ **JSON prediction** with coordinates, confidence, area
- ✅ **Visual overlay** showing bounding boxes
- ✅ **QC status** (VERIFIABLE/NOT_VERIFIABLE)
- ✅ **Metadata** (image source, timestamp)

---

## 🐛 Troubleshooting

### "API key not configured"
→ Check your `.env` file exists and has correct key

### "Failed to fetch satellite image"
→ Check internet connection, try different location

### "All Gemini models failed"
→ Verify API key is valid, check rate limits

### ModuleNotFoundError
→ Run: `pip3 install -r requirements.txt`

---

## 📊 Example Output

```json
{
  "sample_id": 1,
  "lat": 12.9716,
  "lon": 77.5946,
  "has_solar": true,
  "confidence": 0.92,
  "pv_area_sqm_est": 23.5,
  "buffer_radius_sqft": 1200,
  "qc_status": "VERIFIABLE",
 "bbox_or_mask": "0.25,0.30,0.35,0.40",
  "image_metadata": {...}
}
```

---

## 🎓 Next Steps

- Read full documentation: `README.md`
- Understand the model: `model_card.md`
- Test web interface: `python3 app.py` then visit http://localhost:5001

---

**Need help?** Open an issue on GitHub or check the full README.md
