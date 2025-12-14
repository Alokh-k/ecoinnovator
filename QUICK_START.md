# Quick Start Guide - Running the Pipeline

## Step-by-Step Instructions

### 1. Install Dependencies (One-time setup)

```bash
pip install -r requirements.txt
```

### 2. Get Gemini API Key (FREE)

1. Visit: https://aistudio.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key

### 3. Create .env File

```bash
echo "GEMINI_API_KEY=your-actual-api-key-here" > .env
```

**Important:** Replace `your-actual-api-key-here` with your actual key from step 2.

### 4. Prepare Input File

Your Excel file (`sample_input.xlsx`) should have these columns:
- `sample_id` (integer)
- `latitude` (float)
- `longitude` (float)

Example:
| sample_id | latitude  | longitude |
|-----------|-----------|-----------|
| 1         | 12.9716   | 77.5946   |
| 2         | 19.0760   | 72.8777   |

### 5. Run the Pipeline

**Basic command:**
```bash
python inference_pipeline.py --input sample_input.xlsx --output results/
```

**With limited samples (for testing):**
```bash
python inference_pipeline.py --input sample_input.xlsx --output results/ --max-samples 5
```

### 6. Check Results

Results will be in the `results/` directory:
- `Artefacts/` - Overlay images with bounding boxes
- `Prediction files/` - Individual JSON files per sample
- `predictions.json` - All predictions in one file
- `summary_report.txt` - Human-readable summary

## Troubleshooting

**"ModuleNotFoundError"**: Run `pip install -r requirements.txt`

**"API key not configured"**: Check `.env` file exists and has correct key

**"Missing required columns"**: Verify Excel file has `sample_id`, `latitude`, `longitude` columns

**"Failed to fetch satellite image"**: Check internet connection

## That's It!

The pipeline will:
1. ✅ Read your Excel file
2. ✅ Fetch satellite images (FREE, no API key needed)
3. ✅ Detect solar panels using AI
4. ✅ Calculate areas and generate outputs
5. ✅ Save all results to output directory

No hard-coded values - everything is configurable via `config.py`!

