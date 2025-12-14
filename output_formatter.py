"""
Output formatting for competition compliance
Generates JSON files and audit overlay images
"""
import json
import os
from typing import Dict, List
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import base64
from io import BytesIO

from config import ARTIFACTS_DIR, PREDICTIONS_DIR


def format_output_json(sample_id: int, lat: float, lon: float,
                       detection_result: Dict) -> Dict:
    """
    Format detection result into competition-compliant JSON
    
    Args:
        sample_id: Sample identifier
        lat: Latitude
        lon: Longitude
        detection_result: Detection result dictionary
    
    Returns:
        Formatted JSON dictionary
    """
    # Extract relevant fields
    has_solar = detection_result.get('detected', False)
    confidence = detection_result.get('confidence_score', 0.0)
    pv_area_sqm = detection_result.get('pv_area_sqm_est', 0.0)
    buffer_radius = detection_result.get('buffer_radius_sqft', 1200)
    qc_status = detection_result.get('qc_status', 'NOT_VERIFIABLE')
    bboxes = detection_result.get('bboxes', [])
    image_metadata = detection_result.get('image_metadata', {})
    
    # Encode bounding boxes
    bbox_encoded = encode_bboxes(bboxes)
    
    return {
        "sample_id": sample_id,
        "lat": lat,
        "lon": lon,
        "has_solar": has_solar,
        "confidence": round(confidence, 3),
        "pv_area_sqm_est": round(pv_area_sqm, 2),
        "buffer_radius_sqft": buffer_radius,
        "qc_status": qc_status,
        "bbox_or_mask": bbox_encoded,
        "image_metadata": image_metadata
    }


def encode_bboxes(bboxes: List[Dict]) -> str:
    """
    Encode bounding boxes as string for JSON storage
    
    Args:
        bboxes: List of bounding box dictionaries
    
    Returns:
        Encoded string representation
    """
    if not bboxes:
        return ""
    
    # Format: "x_min,y_min,x_max,y_max;x_min,y_min,x_max,y_max;..."
    bbox_strings = []
    for bbox in bboxes:
        bbox_str = f"{bbox.get('x_min', 0):.3f},{bbox.get('y_min', 0):.3f}," \
                   f"{bbox.get('x_max', 0):.3f},{bbox.get('y_max', 0):.3f}"
        bbox_strings.append(bbox_str)
    
    return ";".join(bbox_strings)


def generate_audit_overlay(image_data: bytes, bboxes: List[Dict],
                           sample_id: int, output_dir: str,
                           has_solar: bool, confidence: float,
                           qc_status: str) -> str:
    """
    Generate audit overlay image with bounding boxes
    
    Args:
        image_data: Raw image bytes
        bboxes: List of bounding box dictionaries (normalized 0-1)
        sample_id: Sample identifier
        output_dir: Output directory for artifacts
        has_solar: Whether solar panels detected
        confidence: Detection confidence
        qc_status: QC status
    
    Returns:
        Path to saved overlay image
    """
    # Create output directory if needed
    os.makedirs(output_dir, exist_ok=True)
    
    # Load image
    image = Image.open(BytesIO(image_data))
    width, height = image.size
    
    # Create drawing context
    draw = ImageDraw.Draw(image, 'RGBA')
    
    # Color scheme based on detection
    if has_solar:
        bbox_color = (0, 255, 0, 180)  # Green for detected
        fill_color = (0, 255, 0, 50)
    else:
        bbox_color = (255, 165, 0, 180)  # Orange for no detection
        fill_color = (255, 165, 0, 30)
    
    # Draw bounding boxes
    for bbox in bboxes:
        x_min = bbox.get('x_min', 0) * width
        y_min = bbox.get('y_min', 0) * height
        x_max = bbox.get('x_max', 0) * width
        y_max = bbox.get('y_max', 0) * height
        
        # Draw filled rectangle
        draw.rectangle([x_min, y_min, x_max, y_max], 
                      fill=fill_color, outline=bbox_color, width=3)
        
        # Add label if available
        if 'power' in bbox:
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
            except:
                font = ImageFont.load_default()
            
            label = f"{bbox.get('power', 'N/A')}"
            draw.text((x_min + 5, y_min + 5), label, 
                     fill=(255, 255, 255, 255), font=font)
    
    # Add metadata overlay at bottom
    try:
        font_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
        font_small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 12)
    except:
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()
    
    # Draw semi-transparent background for text
    overlay_height = 60
    draw.rectangle([0, height - overlay_height, width, height],
                  fill=(0, 0, 0, 180))
    
    # Add text information
    status_text = f"Sample ID: {sample_id} | Solar: {'YES' if has_solar else 'NO'} | " \
                  f"Confidence: {confidence:.2f} | QC: {qc_status}"
    draw.text((10, height - 45), status_text, fill=(255, 255, 255, 255), font=font_large)
    
    panel_count = len(bboxes)
    detail_text = f"Detected Panels: {panel_count} | Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    draw.text((10, height - 20), detail_text, fill=(200, 200, 200, 255), font=font_small)
    
    # Save image
    output_path = os.path.join(output_dir, f"sample_{sample_id}_overlay.png")
    image.save(output_path, 'PNG')
    
    return output_path


def save_prediction_json(sample_id: int, prediction_data: Dict, 
                        output_dir: str) -> str:
    """
    Save individual prediction as JSON file
    
    Args:
        sample_id: Sample identifier
        prediction_data: Formatted prediction dictionary
        output_dir: Output directory
    
    Returns:
        Path to saved JSON file
    """
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, f"sample_{sample_id}.json")
    
    with open(output_path, 'w') as f:
        json.dump(prediction_data, f, indent=2)
    
    return output_path


def save_batch_predictions(predictions: List[Dict], output_dir: str) -> str:
    """
    Save all predictions as single JSON file
    
    Args:
        predictions: List of prediction dictionaries
        output_dir: Output directory
    
    Returns:
        Path to saved JSON file
    """
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, "predictions.json")
    
    batch_data = {
        "timestamp": datetime.now().isoformat(),
        "total_samples": len(predictions),
        "predictions": predictions
    }
    
    with open(output_path, 'w') as f:
        json.dump(batch_data, f, indent=2)
    
    return output_path


def create_summary_report(predictions: List[Dict], output_dir: str) -> str:
    """
    Create human-readable summary report
    
    Args:
        predictions: List of prediction dictionaries
        output_dir: Output directory
    
    Returns:
        Path to saved report
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # Calculate statistics
    total = len(predictions)
    has_solar = sum(1 for p in predictions if p.get('has_solar', False))
    verifiable = sum(1 for p in predictions if p.get('qc_status') == 'VERIFIABLE')
    avg_confidence = sum(p.get('confidence', 0) for p in predictions) / total if total > 0 else 0
    total_area = sum(p.get('pv_area_sqm_est', 0) for p in predictions)
    
    report = f"""
EcoInnovators Ideathon 2026 - Solar Panel Detection Summary
============================================================

Processing Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

OVERALL STATISTICS
------------------
Total Samples Processed: {total}
Solar Panels Detected: {has_solar} ({has_solar/total*100:.1f}%)
No Solar Detected: {total - has_solar} ({(total-has_solar)/total*100:.1f}%)

QUALITY CONTROL
---------------
Verifiable: {verifiable} ({verifiable/total*100:.1f}%)
Not Verifiable: {total - verifiable} ({(total-verifiable)/total*100:.1f}%)

METRICS
-------
Average Confidence: {avg_confidence:.3f}
Total PV Area Estimated: {total_area:.2f} m²

SAMPLE BREAKDOWN
----------------
"""
    
    for pred in predictions:
        report += f"\nSample {pred['sample_id']}: "
        report += f"{'✓ SOLAR' if pred['has_solar'] else '✗ NO SOLAR'} "
        report += f"(conf: {pred['confidence']:.2f}, "
        report += f"area: {pred['pv_area_sqm_est']:.2f} m², "
        report += f"QC: {pred['qc_status']})"
    
    report += f"\n\n{'='*60}\n"
    
    output_path = os.path.join(output_dir, "summary_report.txt")
    with open(output_path, 'w') as f:
        f.write(report)
    
    return output_path
