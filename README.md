# EcoInnovators Ideathon 2026 - AI-Powered Rooftop PV Detection

A complete pipeline for detecting rooftop solar panel installations from satellite imagery. This system automatically processes batch inputs, detects solar panels, quantifies their area, and generates audit-friendly outputs.

## 🔒 Security Note

**IMPORTANT**: Never commit your `.env` file or API keys to git. The `.env` file is already in `.gitignore` and will not be tracked. Always use environment variables for sensitive information.

## 🚀 Quick Start

### Option 1: Docker (Recommended)

**Quick Docker setup:**
```bash
# Build the image
docker build -t ecoinnovator-solar-detection .

# Run with Docker
docker run --rm \
  -e GEMINI_API_KEY=your-api-key-here \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output \
  ecoinnovator-solar-detection \
  python inference_pipeline.py --input /app/input/sample_input.xlsx --output /app/output
```

**Or use Docker Compose:**
```bash
# Create .env file with your API key
echo "GEMINI_API_KEY=your-api-key-here" > .env

# Place input file in input/ directory
mkdir -p input && cp sample_input.xlsx input/

# Run
docker-compose up
```

See [DOCKER.md](DOCKER.md) for detailed Docker instructions and Docker Hub setup.

### Option 2: Local Python Installation

### Prerequisites

- Python 3.10.x (see `python_version.txt`)
- Google Gemini API Key (FREE tier - no credit card required)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Set Up API Key

1. Get your FREE Google Gemini API key from: https://aistudio.google.com/app/apikey
2. Create a `.env` file in the project root:
   ```bash
   echo "GEMINI_API_KEY=your-api-key-here" > .env
   ```
   Or manually create `.env` with:
   ```
   GEMINI_API_KEY=AIza...your-actual-key-here
   ```

**Note:** The FREE tier provides:
- 60 requests per minute
- 1,500 requests per day
- No credit card required

### Step 3: Prepare Input File

Create an Excel file (`.xlsx`) with the following columns:
- `sample_id` (integer)
- `latitude` (float, WGS84)
- `longitude` (float, WGS84)

Example (`sample_input.xlsx`):
| sample_id | latitude  | longitude |
|-----------|-----------|-----------|
| 1         | 12.9716   | 77.5946   |
| 2         | 19.0760   | 72.8777   |

### Step 4: Run the Pipeline

```bash
python inference_pipeline.py --input sample_input.xlsx --output results/
```

**Options:**
- `--input`: Path to input Excel file (required)
- `--output`: Output directory for results (required)
- `--max-samples`: Limit number of samples to process (optional, for testing)

**Example with limited samples:**
```bash
python inference_pipeline.py --input sample_input.xlsx --output results/ --max-samples 5
```

## 📁 Output Structure

The pipeline generates the following structure in your output directory:

```
results/
├── Artefacts/
│   ├── sample_1_overlay.png
│   ├── sample_2_overlay.png
│   └── ...
├── Prediction files/
│   ├── sample_1.json
│   ├── sample_2.json
│   └── ...
├── predictions.json          # Batch predictions
└── summary_report.txt        # Human-readable summary
```

## 📊 Output Format

Each prediction JSON file follows the competition format:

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
  "bbox_or_mask": "0.123,0.456,0.789,0.012",
  "image_metadata": {
    "source": "Esri World Imagery",
    "zoom": 19,
    "capture_date": "Unknown",
    "fetch_timestamp": "2025-12-12T20:30:00"
  }
}
```

### QC Status Values

- **VERIFIABLE**: Clear evidence either way (present/not present)
- **NOT_VERIFIABLE**: Insufficient evidence (low resolution, heavy shadow/cloud, occlusion, stale imagery)

## 🔧 How It Works

1. **Fetch**: Automatically retrieves high-resolution satellite imagery from Esri World Imagery (FREE, no API key needed)
2. **Classify**: Uses Google Gemini AI to detect solar panels within buffer zones (1200 sq ft primary, 2400 sq ft secondary)
3. **Quantify**: Estimates total PV area (m²) with largest overlap in buffer zone
4. **Explainability**: Generates audit overlay images with bounding boxes and metadata
5. **Store**: Saves JSON files and artifacts in organized structure

## 📋 Configuration

All settings are centralized in `config.py`. Key parameters:

- **Buffer Zones**: 1200 sq ft (primary), 2400 sq ft (secondary)
- **Zoom Level**: 19 (high resolution)
- **Confidence Threshold**: 0.5
- **Image Source**: Esri World Imagery (free)

## 🛠️ Troubleshooting

### API Key Issues

**Error**: "Google Gemini API key not configured"

**Solution**:
1. Check `.env` file exists in project root
2. Verify `GEMINI_API_KEY=your-key-here` is set correctly
3. No quotes around the key value
4. Restart terminal/command prompt after creating `.env`

### Missing Dependencies

**Error**: `ModuleNotFoundError: No module named 'pandas'`

**Solution**:
```bash
pip install -r requirements.txt
```

### Excel File Issues

**Error**: "Missing required columns"

**Solution**: Ensure your Excel file has exactly these columns:
- `sample_id` (integer)
- `latitude` (float)
- `longitude` (float)

### Image Fetch Failures

**Error**: "Failed to fetch satellite image"

**Solution**:
- Check internet connection
- Esri tiles are free but require internet access
- Some locations may have limited satellite coverage

## 📦 Project Structure

```
ecoinnovator/
├── inference_pipeline.py    # Main pipeline entry point
├── detection.py             # Core detection logic
├── output_formatter.py      # JSON and artifact generation
├── geometry_utils.py        # Geospatial calculations
├── config.py                # Configuration settings
├── requirements.txt         # Python dependencies
├── python_version.txt       # Python version requirement
├── sample_input.xlsx        # Example input file
└── README.md                # This file
```

## 🎯 Competition Compliance

This implementation follows all EcoInnovators Ideathon 2026 requirements:

✅ **Input**: Excel file with sample_id, latitude, longitude  
✅ **Output**: JSON files with required fields  
✅ **Artifacts**: Audit overlay images (PNG)  
✅ **Buffer Zones**: 1200 sq ft primary, 2400 sq ft secondary  
✅ **QC Status**: VERIFIABLE / NOT_VERIFIABLE  
✅ **Area Estimation**: Square meters with buffer overlap  
✅ **No Hard-coding**: All values configurable via `config.py`  

## 📝 Logging

The pipeline logs all operations to `inference.log` and console output. Logs include:
- Processing status for each sample
- Detection results (solar detected/not detected)
- Confidence scores and QC status
- Error messages with details

## 🔒 License

MIT License - See LICENSE file for details

## 🙏 Credits

- **Esri World Imagery**: Free satellite imagery tiles
- **Google Gemini API**: Free tier AI analysis
- **OpenStreetMap**: Geospatial data
- **Shapely/PyProj**: Geospatial calculations

## 📞 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review `inference.log` for detailed error messages
3. Verify your input file format matches the example

---

**Built for EcoInnovators Ideathon 2026 - AI-Powered Rooftop PV Detection Challenge**
