"""
Main inference pipeline for batch processing
Reads Excel input, processes locations, generates outputs
"""
import argparse
import logging
import os
import sys
from typing import List, Dict
import pandas as pd
from tqdm import tqdm

from config import (
    BUFFER_RADIUS_PRIMARY,
    BUFFER_RADIUS_SECONDARY,
    ARTIFACTS_DIR,
    PREDICTIONS_DIR,
    LOG_FILE,
    LOG_LEVEL
)
from detection import detect_solar_panels
from output_formatter import (
    format_output_json,
    generate_audit_overlay,
    save_prediction_json,
    save_batch_predictions,
    create_summary_report
)


# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


def load_input_excel(file_path: str) -> pd.DataFrame:
    """
    Load and validate input Excel file
    
    Args:
        file_path: Path to Excel file
    
    Returns:
        Validated DataFrame
    """
    logger.info(f"Loading input file: {file_path}")
    
    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        raise ValueError(f"Failed to read Excel file: {str(e)}")
    
    # Validate required columns
    required_cols = ['sample_id', 'latitude', 'longitude']
    missing_cols = [col for col in required_cols if col not in df.columns]
    
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")
    
    # Validate data types and ranges
    df['sample_id'] = df['sample_id'].astype(int)
    df['latitude'] = df['latitude'].astype(float)
    df['longitude'] = df['longitude'].astype(float)
    
    # Check coordinate ranges
    invalid_coords = df[
        (df['latitude'] < -90) | (df['latitude'] > 90) |
        (df['longitude'] < -180) | (df['longitude'] > 180)
    ]
    
    if not invalid_coords.empty:
        logger.warning(f"Found {len(invalid_coords)} invalid coordinates")
        df = df.drop(invalid_coords.index)
    
    logger.info(f"Loaded {len(df)} valid samples")
    return df


def process_single_location(sample_id: int, lat: float, lon: float,
                           output_dir: str) -> Dict:
    """
    Process a single location through the detection pipeline
    
    Args:
        sample_id: Sample identifier
        lat: Latitude
        lon: Longitude
        output_dir: Output directory for results
    
    Returns:
        Prediction dictionary
    """
    logger.info(f"Processing sample {sample_id}: ({lat:.6f}, {lon:.6f})")
    
    try:
        # Try primary buffer radius first (1200 sq ft)
        detection_result = detect_solar_panels(lat, lon, BUFFER_RADIUS_PRIMARY)
        
        # If no panels found in primary buffer, try secondary (2400 sq ft)
        if not detection_result['detected']:
            logger.info(f"  No panels in primary buffer, trying secondary buffer...")
            detection_result = detect_solar_panels(lat, lon, BUFFER_RADIUS_SECONDARY)
        
        # Format output JSON
        prediction = format_output_json(sample_id, lat, lon, detection_result)
        
        # Generate audit overlay
        artifacts_dir = os.path.join(output_dir, ARTIFACTS_DIR)
        overlay_path = generate_audit_overlay(
            image_data=detection_result['image_data'],
            bboxes=detection_result['bboxes'],
            sample_id=sample_id,
            output_dir=artifacts_dir,
            has_solar=detection_result['detected'],
            confidence=detection_result['confidence_score'],
            qc_status=detection_result['qc_status']
        )
        
        # Save individual prediction JSON
        predictions_dir = os.path.join(output_dir, PREDICTIONS_DIR)
        json_path = save_prediction_json(sample_id, prediction, predictions_dir)
        
        logger.info(f"  ✓ Result: {'SOLAR DETECTED' if prediction['has_solar'] else 'NO SOLAR'} "
                   f"(confidence: {prediction['confidence']:.2f}, "
                   f"area: {prediction['pv_area_sqm_est']:.2f} m², "
                   f"QC: {prediction['qc_status']})")
        
        return prediction
        
    except Exception as e:
        logger.error(f"  ✗ Error processing sample {sample_id}: {str(e)}")
        
        # Return error result
        return {
            'sample_id': sample_id,
            'lat': lat,
            'lon': lon,
            'has_solar': False,
            'confidence': 0.0,
            'pv_area_sqm_est': 0.0,
            'buffer_radius_sqft': BUFFER_RADIUS_PRIMARY,
            'qc_status': 'NOT_VERIFIABLE',
            'bbox_or_mask': '',
            'image_metadata': {'error': str(e)},
            'error': str(e)
        }


def process_batch(input_file: str, output_dir: str, 
                 max_samples: int = None) -> List[Dict]:
    """
    Process entire batch of locations
    
    Args:
        input_file: Path to input Excel file
        output_dir: Output directory
        max_samples: Maximum number of samples to process (for testing)
    
    Returns:
        List of prediction dictionaries
    """
    # Load input data
    df = load_input_excel(input_file)
    
    # Limit samples if specified
    if max_samples:
        df = df.head(max_samples)
        logger.info(f"Limited to first {max_samples} samples for testing")
    
    # Create output directories
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(os.path.join(output_dir, ARTIFACTS_DIR), exist_ok=True)
    os.makedirs(os.path.join(output_dir, PREDICTIONS_DIR), exist_ok=True)
    
    # Process each location
    predictions = []
    
    with tqdm(total=len(df), desc="Processing locations") as pbar:
        for idx, row in df.iterrows():
            prediction = process_single_location(
                sample_id=row['sample_id'],
                lat=row['latitude'],
                lon=row['longitude'],
                output_dir=output_dir
            )
            predictions.append(prediction)
            pbar.update(1)
    
    # Save batch predictions
    batch_json_path = save_batch_predictions(predictions, output_dir)
    logger.info(f"Saved batch predictions to: {batch_json_path}")
    
    # Create summary report
    summary_path = create_summary_report(predictions, output_dir)
    logger.info(f"Created summary report: {summary_path}")
    
    # Print summary statistics
    total = len(predictions)
    detected = sum(1 for p in predictions if p['has_solar'])
    verifiable = sum(1 for p in predictions if p['qc_status'] == 'VERIFIABLE')
    
    logger.info(f"\n{'='*60}")
    logger.info(f"BATCH PROCESSING COMPLETE")
    logger.info(f"{'='*60}")
    logger.info(f"Total samples: {total}")
    logger.info(f"Solar detected: {detected} ({detected/total*100:.1f}%)")
    logger.info(f"Verifiable: {verifiable} ({verifiable/total*100:.1f}%)")
    logger.info(f"{'='*60}\n")
    
    return predictions


def main():
    """
    Main entry point for inference pipeline
    """
    parser = argparse.ArgumentParser(
        description='EcoInnovators Solar Panel Detection - Inference Pipeline'
    )
    parser.add_argument(
        '--input',
        required=True,
        help='Path to input Excel file with sample_id, latitude, longitude columns'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Output directory for results'
    )
    parser.add_argument(
        '--max-samples',
        type=int,
        default=None,
        help='Maximum number of samples to process (for testing)'
    )
    
    args = parser.parse_args()
    
    logger.info("="*60)
    logger.info("EcoInnovators Ideathon 2026 - Solar Panel Detection")
    logger.info("="*60)
    logger.info(f"Input file: {args.input}")
    logger.info(f"Output directory: {args.output}")
    logger.info("="*60 + "\n")
    
    try:
        predictions = process_batch(
            input_file=args.input,
            output_dir=args.output,
            max_samples=args.max_samples
        )
        
        logger.info("Pipeline completed successfully!")
        return 0
        
    except Exception as e:
        logger.error(f"Pipeline failed: {str(e)}", exc_info=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())
