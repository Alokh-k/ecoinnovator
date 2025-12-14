"""
Detection module - Core solar panel detection logic
Refactored from app.py for batch processing
"""
import base64
import requests
import math
import re
from typing import Dict, List, Tuple, Optional
from datetime import datetime

from config import (
    GEMINI_API_KEY,
    GEMINI_MODELS,
    DEFAULT_ZOOM_LEVEL,
    IMAGE_TILE_SIZE,
    FETCH_TILE_GRID,
    ESRI_SATELLITE_URL,
    CONFIDENCE_THRESHOLD,
    MIN_PANEL_AREA_SQM,
    MAX_PANEL_AREA_SQM,
    QC_MIN_IMAGE_QUALITY,
    QC_MAX_CLOUD_COVER
)
from geometry_utils import (
    latlon_to_tile,
    calculate_panel_area_sqm,
    check_bbox_buffer_overlap,
    create_buffer_zone
)


def fetch_satellite_image(lat: float, lon: float, zoom: int = None) -> Tuple[str, bytes, Dict]:
    """
    Fetch satellite image for given coordinates
    
    Args:
        lat: Latitude
        lon: Longitude
        zoom: Zoom level (uses default if None)
    
    Returns:
        (image_url, image_data, metadata)
    """
    if zoom is None:
        zoom = DEFAULT_ZOOM_LEVEL
    
    try:
        # Get tile coordinates
        tile_x, tile_y = latlon_to_tile(lat, lon, zoom)
        
        # Fetch center tile
        tile_url = ESRI_SATELLITE_URL.format(z=zoom, y=tile_y, x=tile_x)
        
        response = requests.get(tile_url, timeout=10)
        response.raise_for_status()
        
        image_data = response.content
        
        metadata = {
            'source': 'Esri World Imagery',
            'zoom': zoom,
            'tile_x': tile_x,
            'tile_y': tile_y,
            'capture_date': 'Unknown',  # Esri doesn't provide this
            'fetch_timestamp': datetime.now().isoformat()
        }
        
        return tile_url, image_data, metadata
        
    except Exception as e:
        raise ValueError(f"Failed to fetch satellite image: {str(e)}")


def analyze_with_gemini(image_data: bytes) -> Dict:
    """
    Analyze image using Google Gemini API
    
    Args:
        image_data: Raw image bytes
    
    Returns:
        Analysis results dictionary
    """
    if not GEMINI_API_KEY or GEMINI_API_KEY == 'your-gemini-api-key-here':
        raise ValueError(
            "Google Gemini API key not configured. "
            "Please set GEMINI_API_KEY in your .env file."
        )
    
    # Prepare image
    image_base64 = base64.b64encode(image_data).decode('utf-8')
    
    # Create detailed prompt for bounding box detection
    prompt = """Analyze this satellite/aerial image for rooftop solar panel installations.

IMPORTANT: Provide precise bounding box coordinates in NORMALIZED format (0.0 to 1.0).

For each solar panel installation found, provide:
1. Bounding box: x_min, y_min, x_max, y_max (all between 0.0-1.0)
   - x=0.0 is LEFT edge, x=1.0 is RIGHT edge
   - y=0.0 is TOP edge, y=1.0 is BOTTOM edge
2. Power estimate in kW
3. Size category (Small/Medium/Large residential or Commercial)
4. Brief description of location on roof

Use this EXACT format:

COUNT: [number]
BBOX 1: x_min=[0.0-1.0], y_min=[0.0-1.0], x_max=[0.0-1.0], y_max=[0.0-1.0], power=[X]kW, size=[category], description=[brief location]
BBOX 2: x_min=[0.0-1.0], y_min=[0.0-1.0], x_max=[0.0-1.0], y_max=[0.0-1.0], power=[X]kW, size=[category], description=[brief location]
...
CONFIDENCE: [High/Medium/Low]
QUALITY: [Good/Fair/Poor] - assess image quality, cloud cover, obstructions
EXPLANATION: [what you observed]

If no solar panels are visible, respond with COUNT: 0

Be conservative - only mark clear solar panel installations, not similar-looking structures."""

    # Try models in order of preference
    result_text = None
    last_error = None
    
    for api_version, model_name in GEMINI_MODELS:
        try:
            gemini_url = f"https://generativelanguage.googleapis.com/{api_version}/models/{model_name}:generateContent?key={GEMINI_API_KEY}"
            
            payload = {
                "contents": [{
                    "parts": [
                        {"text": prompt},
                        {
                            "inline_data": {
                                "mime_type": "image/png",
                                "data": image_base64
                            }
                        }
                    ]
                }],
                "generationConfig": {
                    "maxOutputTokens": 1000,
                    "temperature": 0.1  # Lower temperature for more consistent results
                }
            }
            
            response = requests.post(gemini_url, json=payload, timeout=30)
            
            if response.status_code == 200:
                result_data = response.json()
                result_text = result_data['candidates'][0]['content']['parts'][0]['text']
                print(f"✓ Successfully used model: {model_name}")
                break
            else:
                error_msg = response.json().get('error', {}).get('message', response.text)
                last_error = f"{model_name}: {error_msg}"
                continue
                
        except Exception as e:
            last_error = f"{model_name}: {str(e)}"
            continue
    
    if not result_text:
        raise Exception(f"All Gemini models failed. Last error: {last_error}")
    
    # Parse the response
    return parse_gemini_response(result_text)


def parse_gemini_response(response_text: str) -> Dict:
    """
    Parse Gemini API response to extract structured data
    
    Args:
        response_text: Raw text response from Gemini
    
    Returns:
        Structured dictionary with detection results
    """
    # Extract count
    count_match = re.search(r'COUNT:\s*(\d+)', response_text, re.IGNORECASE)
    panel_count = int(count_match.group(1)) if count_match else 0
    
    # Extract bounding boxes
    bbox_pattern = r'BBOX\s+\d+:\s*x_min=([\d.]+),\s*y_min=([\d.]+),\s*x_max=([\d.]+),\s*y_max=([\d.]+),\s*power=([\d.]+)kW?,\s*size=([^,]+),\s*description=([^\n]+)'
    bbox_matches = re.finditer(bbox_pattern, response_text, re.IGNORECASE)
    
    bboxes = []
    for match in bbox_matches:
        x_min, y_min, x_max, y_max, power, size, description = match.groups()
        bboxes.append({
            'x_min': float(x_min),
            'y_min': float(y_min),
            'x_max': float(x_max),
            'y_max': float(y_max),
            'power': f'{power}kW',
            'size': size.strip(),
            'location': description.strip()
        })
    
    # Extract confidence
    conf_match = re.search(r'CONFIDENCE:\s*([^\n]+)', response_text, re.IGNORECASE)
    confidence_text = conf_match.group(1).strip() if conf_match else 'Low'
    
    # Convert to numeric
    confidence_map = {'high': 0.9, 'medium': 0.7, 'low': 0.5}
    confidence_score = confidence_map.get(confidence_text.lower(), 0.5)
    
    # Extract quality assessment
    quality_match = re.search(r'QUALITY:\s*([^\n]+)', response_text, re.IGNORECASE)
    quality_text = quality_match.group(1).strip() if quality_match else 'Unknown'
    
    # Extract explanation
    expl_match = re.search(r'EXPLANATION:\s*([^\n]+(?:\n[^\n]+)*)', response_text, re.IGNORECASE)
    explanation = expl_match.group(1).strip() if expl_match else response_text
    
    return {
        'detected': panel_count > 0,
        'panel_count': panel_count,
        'bboxes': bboxes,
        'confidence_text': confidence_text,
        'confidence_score': confidence_score,
        'quality_text': quality_text,
        'explanation': explanation,
        'raw_response': response_text
    }


def assess_qc_status(image_quality: str, confidence_score: float, 
                    explanation: str) -> str:
    """
    Assess QC status based on image quality and confidence
    
    Args:
        image_quality: Quality assessment from AI (Good/Fair/Poor)
        confidence_score: Detection confidence (0-1)
        explanation: AI explanation text
    
    Returns:
        QC status: VERIFIABLE or NOT_VERIFIABLE
    """
    # Check for quality indicators
    poor_indicators = [
        'cloud', 'shadow', 'occlud', 'obstruct', 'unclear',
        'poor quality', 'low resolution', 'blurry', 'hazy'
    ]
    
    explanation_lower = explanation.lower()
    quality_lower = image_quality.lower()
    
    # Check if any poor indicators are present
    has_quality_issues = any(indicator in explanation_lower or indicator in quality_lower 
                            for indicator in poor_indicators)
    
    # Determine verifiability
    if has_quality_issues or quality_lower == 'poor':
        return 'NOT_VERIFIABLE'
    
    if confidence_score < CONFIDENCE_THRESHOLD and quality_lower != 'good':
        return 'NOT_VERIFIABLE'
    
    return 'VERIFIABLE'


def detect_solar_panels(lat: float, lon: float, buffer_radius_sqft: int = 1200) -> Dict:
    """
    Main detection function - detects solar panels at given location
    
    Args:
        lat: Latitude
        lon: Longitude
        buffer_radius_sqft: Buffer radius in square feet
    
    Returns:
        Complete detection result dictionary
    """
    # Fetch satellite image
    image_url, image_data, image_metadata = fetch_satellite_image(lat, lon)
    
    # Analyze with AI
    ai_result = analyze_with_gemini(image_data)
    
    # Create buffer zone
    buffer_zone, buffer_radius_m = create_buffer_zone(lat, lon, buffer_radius_sqft)
    
    # Get tile coordinates for area calculations
    tile_x, tile_y = latlon_to_tile(lat, lon, DEFAULT_ZOOM_LEVEL)
    
    # Calculate areas and check overlaps
    total_pv_area = 0.0
    filtered_bboxes = []
    
    for bbox in ai_result['bboxes']:
        # Calculate area
        area_sqm = calculate_panel_area_sqm(
            bbox, tile_x, tile_y, DEFAULT_ZOOM_LEVEL, IMAGE_TILE_SIZE
        )
        
        # Check overlap with buffer zone
        overlap_area, overlap_pct = check_bbox_buffer_overlap(
            bbox, buffer_zone, tile_x, tile_y, DEFAULT_ZOOM_LEVEL, IMAGE_TILE_SIZE
        )
        
        # Only include panels with significant overlap (>50%)
        if overlap_pct > 50:
            bbox['area_sqm'] = area_sqm
            bbox['overlap_area_sqm'] = overlap_area
            bbox['overlap_percentage'] = overlap_pct
            filtered_bboxes.append(bbox)
            total_pv_area += overlap_area
    
    # Assess QC status
    qc_status = assess_qc_status(
        ai_result.get('quality_text', 'Unknown'),
        ai_result.get('confidence_score', 0.5),
        ai_result.get('explanation', '')
    )
    
    # Compile final result
    result = {
        'detected': len(filtered_bboxes) > 0,
        'confidence_score': ai_result['confidence_score'],
        'pv_area_sqm_est': total_pv_area,
        'buffer_radius_sqft': buffer_radius_sqft,
        'qc_status': qc_status,
        'bboxes': filtered_bboxes,
        'panel_count': len(filtered_bboxes),
        'image_data': image_data,
        'image_url': image_url,
        'image_metadata': image_metadata,
        'buffer_zone': buffer_zone,
        'explanation': ai_result.get('explanation', ''),
        'raw_ai_response': ai_result.get('raw_response', '')
    }
    
    return result
