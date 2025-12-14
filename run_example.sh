#!/bin/bash
# Example script to run the inference pipeline

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "Please create .env file with your Gemini API key:"
    echo "  echo 'GEMINI_API_KEY=your-key-here' > .env"
    exit 1
fi

# Check if input file exists
if [ ! -f "sample_input.xlsx" ]; then
    echo "⚠️  sample_input.xlsx not found!"
    echo "Please create an Excel file with sample_id, latitude, longitude columns"
    exit 1
fi

# Run the pipeline
echo "🚀 Starting inference pipeline..."
python inference_pipeline.py --input sample_input.xlsx --output results/

echo "✅ Pipeline completed! Check results/ directory for outputs."

