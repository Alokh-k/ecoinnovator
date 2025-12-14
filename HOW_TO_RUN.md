# How to Run the Program

## Prerequisites Check

✅ Python 3.10.x installed  
✅ Internet connection (for satellite imagery and AI API)  
✅ Google Gemini API key (FREE - get from https://aistudio.google.com/app/apikey)

## Installation (One-time)

```bash
# Install all dependencies
pip install -r requirements.txt
```

## Setup (One-time)

1. **Get Gemini API Key:**
   - Go to: https://aistudio.google.com/app/apikey
   - Sign in and create API key
   - Copy the key

2. **Create .env file:**
   ```bash
   echo "GEMINI_API_KEY=your-actual-key-here" > .env
   ```
   Replace `your-actual-key-here` with your real API key.

## Running the Program

### Basic Usage

```bash
python inference_pipeline.py --input sample_input.xlsx --output results/
```

**Arguments:**
- `--input`: Path to your Excel file (required)
- `--output`: Directory where results will be saved (required)
- `--max-samples`: Optional - limit number of samples (for testing)

### Example Commands

**Process all samples:**
```bash
python inference_pipeline.py --input sample_input.xlsx --output results/
```

**Process only first 5 samples (for testing):**
```bash
python inference_pipeline.py --input sample_input.xlsx --output results/ --max-samples 5
```

**Use different input/output paths:**
```bash
python inference_pipeline.py --input /path/to/your/data.xlsx --output /path/to/output/
```

## Input File Format

Your Excel file (`.xlsx`) must have these exact columns:

| Column Name | Type   | Description                    |
|-------------|--------|--------------------------------|
| sample_id   | int    | Unique identifier for sample   |
| latitude    | float  | Latitude in WGS84 (e.g., 12.9716) |
| longitude   | float  | Longitude in WGS84 (e.g., 77.5946) |

**Example:**
```
sample_id,latitude,longitude
1,12.9716,77.5946
2,19.0760,72.8777
3,28.6139,77.2090
```

## Output Structure

After running, you'll find:

```
results/
├── Artefacts/              # Visual overlays with bounding boxes
│   ├── sample_1_overlay.png
│   ├── sample_2_overlay.png
│   └── ...
├── Prediction files/       # Individual JSON files
│   ├── sample_1.json
│   ├── sample_2.json
│   └── ...
├── predictions.json        # All predictions in one file
└── summary_report.txt      # Summary statistics
```

## What Happens During Execution

1. **Loading**: Reads Excel file and validates data
2. **Fetching**: Downloads satellite images from Esri (FREE)
3. **Detecting**: Uses AI to detect solar panels
4. **Calculating**: Estimates areas and checks buffer zones
5. **Generating**: Creates JSON files and overlay images
6. **Saving**: Stores all results in output directory

Progress is shown in the terminal with a progress bar.

## Verification

After running, check:
- ✅ `results/` directory created
- ✅ JSON files in `Prediction files/`
- ✅ Overlay images in `Artefacts/`
- ✅ `predictions.json` contains all results
- ✅ `summary_report.txt` shows statistics

## Common Issues

### "ModuleNotFoundError"
**Fix:** `pip install -r requirements.txt`

### "API key not configured"
**Fix:** 
1. Check `.env` file exists
2. Verify key is correct (no quotes, no spaces)
3. Restart terminal

### "Missing required columns"
**Fix:** Ensure Excel has: `sample_id`, `latitude`, `longitude`

### "Failed to fetch satellite image"
**Fix:** Check internet connection

## No Hard-Coded Values

✅ All configuration in `config.py`  
✅ All inputs from Excel file  
✅ All outputs to specified directory  
✅ No test data or hard-coded coordinates  

## Need Help?

1. Check `inference.log` for detailed error messages
2. Review `README.md` for full documentation
3. Verify your input file format matches the example

---

**Ready to run!** Just execute:
```bash
python inference_pipeline.py --input sample_input.xlsx --output results/
```

