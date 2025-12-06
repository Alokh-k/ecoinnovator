from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
import base64
import requests
from datetime import datetime
import re
import math

# Try to load .env file if python-dotenv is available
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__, static_folder='.')
CORS(app)

# Configuration - Only Google Gemini API key needed (FREE tier)
# Get it from: https://aistudio.google.com/app/apikey
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')

# Create results directory if it doesn't exist
RESULTS_DIR = 'results'
os.makedirs(RESULTS_DIR, exist_ok=True)

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/favicon.png')
def favicon():
    return send_from_directory('.', 'favicon.png')

@app.route('/api/config')
def get_config():
    """Return frontend configuration"""
    return jsonify({
        'status': 'free_mode',
        'message': 'Using free APIs - no keys needed!'
    })

def pixel_to_gps(tile_x, tile_y, zoom, normalized_x, normalized_y):
    """Convert normalized tile coordinates to GPS lat/lng
    
    Args:
        tile_x: X tile coordinate
        tile_y: Y tile coordinate  
        zoom: Zoom level
        normalized_x: Normalized X position within tile (0.0-1.0, left to right)
        normalized_y: Normalized Y position within tile (0.0-1.0, top to bottom)
    
    Returns:
        (latitude, longitude) tuple
    """
    # Convert tile coordinates to lat/lng bounds using Web Mercator projection
    n = 2.0 ** zoom
    
    # Longitude is straightforward
    lon_min = (tile_x / n) * 360.0 - 180.0
    lon_max = ((tile_x + 1) / n) * 360.0 - 180.0
    
    # Latitude requires inverse Mercator projection
    def tile_to_lat(y, z):
        n = 2.0 ** z
        lat_rad = math.atan(math.sinh(math.pi * (1 - 2 * y / n)))
        return math.degrees(lat_rad)
    
    lat_min = tile_to_lat(tile_y + 1, zoom)  # Bottom of tile
    lat_max = tile_to_lat(tile_y, zoom)      # Top of tile
    
    # Interpolate to get actual position
    # Note: y=0.0 is TOP, y=1.0 is BOTTOM, so we interpolate from max to min
    latitude = lat_max - (normalized_y * (lat_max - lat_min))
    longitude = lon_min + (normalized_x * (lon_max - lon_min))
    
    return latitude, longitude


@app.route('/api/analyze-area', methods=['POST'])
def analyze_area():
    """Analyze a selected area on the map for solar panels"""
    try:
        data = request.json
        north = data.get('north')
        south = data.get('south')
        east = data.get('east')
        west = data.get('west')
        center_lat = data.get('center_lat')
        center_lng = data.get('center_lng')

        if None in [north, south, east, west, center_lat, center_lng]:
            return jsonify({'error': 'Missing required coordinates'}), 400

        # Calculate zoom level based on area size
        lat_diff = abs(north - south)
        lng_diff = abs(east - west)
        avg_diff = (lat_diff + lng_diff) / 2
        area_km2 = abs(lat_diff * 111 * lng_diff * 111 * math.cos((north + south) / 2 * math.pi / 180))
        
        # For AI analysis, we need sufficient detail - use minimum zoom 17
        # For large areas, sample many more points to get accurate counts
        if avg_diff > 0.1:
            zoom = 17  # Minimum zoom for AI to detect panels
            # For very large areas, sample more points (up to 25 for huge areas)
            num_samples = min(25, max(9, int(area_km2 / 5) + 1))
        elif avg_diff > 0.05:
            zoom = 17
            num_samples = 9  # Increased from 4
        elif avg_diff > 0.02:
            zoom = 17
            num_samples = 4  # Increased from 2
        else:
            zoom = 18
            num_samples = 1

        print(f"Analyzing area: {south},{west} to {north},{east} at zoom {zoom} ({num_samples} sample points)")

        # Sample multiple points across the area for large selections
        all_panels = []
        total_panel_count = 0
        all_explanations = []
        
        # Generate sample points in a grid pattern
        if num_samples > 1:
            # Create a grid of sample points that covers the entire area
            grid_size = int(math.ceil(math.sqrt(num_samples)))
            lat_step = (north - south) / (grid_size + 1)
            lng_step = (east - west) / (grid_size + 1)
            sample_points = []
            for i in range(1, grid_size + 1):
                for j in range(1, grid_size + 1):
                    if len(sample_points) >= num_samples:
                        break
                    sample_lat = south + lat_step * i
                    sample_lng = west + lng_step * j
                    sample_points.append((sample_lat, sample_lng))
                if len(sample_points) >= num_samples:
                    break
        else:
            sample_points = [(center_lat, center_lng)]
        
        print(f"Generated {len(sample_points)} sample points for area of {area_km2:.2f} km²")
        
        # Analyze each sample point
        analysis_result = None
        all_panel_locations = []  # Store actual GPS locations from bounding boxes
        
        for idx, (sample_lat, sample_lng) in enumerate(sample_points[:num_samples]):
            print(f"Analyzing sample point {idx+1}/{len(sample_points[:num_samples])}: {sample_lat}, {sample_lng}")
            
            # Calculate tile coordinates for this sample point
            def deg2num(lat_deg, lon_deg, zoom):
                lat_rad = math.radians(lat_deg)
                n = 2.0 ** zoom
                xtile = int((lon_deg + 180.0) / 360.0 * n)
                ytile = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)
                return (xtile, ytile)
            
            tile_x, tile_y = deg2num(sample_lat, sample_lng, zoom)
            
            # Fetch satellite image for this sample point
            image_url, image_data = fetch_satellite_image_by_coords(sample_lat, sample_lng, zoom)
            
            if not image_url:
                print(f"Failed to fetch image for sample point {idx+1}")
                continue

            # Analyze with AI
            sample_result = analyze_with_ai(image_url, image_data)
            
            # Collect results
            sample_panels = extract_panel_info(sample_result)
            sample_count = sample_result.get('panel_count', len(sample_panels))
            total_panel_count += sample_count
            
            # Convert bounding boxes to GPS coordinates
            for panel in sample_panels:
                # Check if panel has bounding box data
                if 'x_min' in panel and 'y_min' in panel:
                    # Calculate center of bounding box
                    center_x = (panel['x_min'] + panel['x_max']) / 2.0
                    center_y = (panel['y_min'] + panel['y_max']) / 2.0
                    
                    # Convert to GPS
                    lat, lng = pixel_to_gps(tile_x, tile_y, zoom, center_x, center_y)
                    
                    all_panel_locations.append({
                        'lat': lat,
                        'lng': lng,
                        'power': panel.get('power', 'N/A')
                    })
                    
                    print(f"  Converted bbox center ({center_x:.3f}, {center_y:.3f}) to GPS ({lat:.6f}, {lng:.6f})")
            
            if sample_panels:
                all_panels.extend(sample_panels)
            
            if sample_result.get('explanation'):
                all_explanations.append(f"Sample {idx+1}: {sample_result.get('explanation', '')[:100]}...")
            
            # Store first result for single sample case
            if analysis_result is None:
                analysis_result = sample_result
        
        # Combine results for multiple samples
        if num_samples > 1:
            # Average the results for multiple samples
            analysis_result = {
                'detected': total_panel_count > 0,
                'panel_count': total_panel_count,
                'estimated_power': f"{sum([float(p.get('power', '0kW').replace('kW', '').strip()) for p in all_panels if p.get('power', '0kW').replace('kW', '').strip().replace('.', '').isdigit()]):.1f}kW" if all_panels else 'N/A',
                'system_size': 'Large area - multiple installations' if total_panel_count > 1 else 'N/A',
                'confidence': 'Medium' if num_samples > 1 else 'High',
                'explanation': f"Analyzed {num_samples} sample points across the area. " + ' '.join(all_explanations[:3]),
                'raw_response': ''
            }
            panels = all_panels if all_panels else []
        else:
            # Single point analysis
            panels = extract_panel_info(analysis_result) if analysis_result else []

        # Panel information already extracted above
        panel_count = analysis_result.get('panel_count', len(panels))
        
        # If no panels extracted but count > 0, create placeholder panels
        if panel_count > 0 and len(panels) == 0:
            for i in range(panel_count):
                panels.append({
                    'power': analysis_result.get('estimated_power', 'N/A'),
                    'size': analysis_result.get('system_size', 'N/A'),
                    'location': f'Installation {i+1}'
                })
        
        # Calculate total power
        total_power = 0
        for p in panels:
            power_str = p.get('power', '0kW').replace('kW', '').strip()
            try:
                total_power += float(power_str)
            except ValueError:
                pass

        # Use actual panel locations from bounding boxes
        # Fallback to sample point centers if no bounding boxes available
        panel_locations = all_panel_locations if all_panel_locations else []
        
        # If no GPS locations from bounding boxes, fall back to sample points
        # This ensures users always see markers showing where analysis was performed
        if not panel_locations and len(sample_points) > 0:
            print(f"No bounding box data available, using {len(sample_points)} sample point centers as markers")
            # Use the detected panel count or default to showing one marker per sample
            num_markers = max(panel_count, len(sample_points)) if panel_count > 0 else len(sample_points)
            
            for i in range(min(num_markers, len(sample_points))):
                sample_lat, sample_lng = sample_points[i]
                panel_locations.append({
                    'lat': sample_lat,
                    'lng': sample_lng,
                    'power': panels[i].get('power', 'N/A') if i < len(panels) else 'Estimated'
                })
        
        print(f"Final panel locations: {len(panel_locations)} markers at GPS coordinates")

        result_data = {
            'panel_count': panel_count,
            'total_power': f'{total_power:.1f}kW' if total_power > 0 else '0 kW',
            'confidence': analysis_result.get('confidence', 'N/A'),
            'panels': panels,
            'panel_locations': panel_locations,
            'explanation': analysis_result.get('explanation', ''),
            'image_url': image_url,
            'area_bounds': {
                'north': north,
                'south': south,
                'east': east,
                'west': west
            },
            'timestamp': datetime.now().isoformat()
        }

        save_results(result_data)

        return jsonify(result_data)

    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze', methods=['POST'])
def analyze_location():
    try:
        data = request.json
        address = data.get('address')
        zoom = data.get('zoom', 18)

        if not address:
            return jsonify({'error': 'Address is required'}), 400

        # Step 1: Fetch satellite image
        print(f"Fetching satellite image for: {address}")
        try:
            image_url, image_data = fetch_satellite_image(address, zoom)
        except ValueError as e:
            return jsonify({'error': str(e)}), 400

        # Step 2: Classify and quantify using AI
        print("Analyzing image with AI...")
        analysis_result = analyze_with_ai(image_url, image_data)

        # Step 3: Extract bounding boxes and explanation
        bounding_boxes = extract_bounding_boxes(analysis_result.get('explanation', ''))
        
        # Step 4: Store results
        result_data = {
            'address': address,
            'zoom': zoom,
            'image_url': image_url,
            'detected': analysis_result.get('detected', False),
            'estimated_power': analysis_result.get('estimated_power', 'N/A'),
            'system_size': analysis_result.get('system_size', 'N/A'),
            'confidence': analysis_result.get('confidence', 'N/A'),
            'explanation': analysis_result.get('explanation', ''),
            'bounding_boxes': bounding_boxes,
            'timestamp': datetime.now().isoformat()
        }

        save_results(result_data)

        return jsonify(result_data)

    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

def fetch_satellite_image_by_coords(lat, lng, zoom=18):
    """Fetch satellite image using FREE Esri World Imagery tiles"""
    try:
        # Use Esri World Imagery (FREE, no API key needed)
        # Calculate tile coordinates
        def deg2num(lat_deg, lon_deg, zoom):
            lat_rad = math.radians(lat_deg)
            n = 2.0 ** zoom
            xtile = int((lon_deg + 180.0) / 360.0 * n)
            ytile = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)
            return (xtile, ytile)
        
        # Get tile coordinates
        xtile, ytile = deg2num(lat, lng, zoom)
        
        # Fetch a 3x3 tile grid for better coverage
        tiles = []
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                tile_url = f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ytile+dy}/{xtile+dx}'
                try:
                    tile_response = requests.get(tile_url, timeout=5)
                    if tile_response.status_code == 200:
                        tiles.append((dx, dy, tile_response.content))
                except:
                    pass
        
        if not tiles:
            raise ValueError("Failed to fetch satellite tiles")
        
        # Combine tiles into a single image
        # For simplicity, use the center tile
        center_tile = None
        for dx, dy, content in tiles:
            if dx == 0 and dy == 0:
                center_tile = content
                break
        
        if not center_tile:
            center_tile = tiles[0][2]  # Use first available tile
        
        # Create a data URL for the image
        image_base64 = base64.b64encode(center_tile).decode('utf-8')
        image_data_url = f"data:image/png;base64,{image_base64}"
        
        # Return the tile URL and data
        tile_url = f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ytile}/{xtile}'
        return tile_url, center_tile
            
    except Exception as e:
        print(f"Error fetching satellite image: {str(e)}")
        raise ValueError(f"Error fetching satellite image: {str(e)}")

def fetch_satellite_image(address, zoom=18):
    """Fetch satellite image using FREE geocoding and Esri tiles"""
    try:
        # Use free Nominatim geocoding (OpenStreetMap)
        geocode_url = 'https://nominatim.openstreetmap.org/search'
        geocode_params = {
            'q': address,
            'format': 'json',
            'limit': 1
        }
        
        geocode_response = requests.get(geocode_url, params=geocode_params, headers={
            'User-Agent': 'SolarPanelDetection/1.0'
        })
        geocode_data = geocode_response.json()
        
        if not geocode_data:
            raise ValueError(f"Geocoding failed: Address not found")
        
        lat = float(geocode_data[0]['lat'])
        lng = float(geocode_data[0]['lon'])
        
        # Use free satellite image fetching
        return fetch_satellite_image_by_coords(lat, lng, zoom)
            
    except ValueError:
        raise
    except Exception as e:
        print(f"Error fetching satellite image: {str(e)}")
        raise ValueError(f"Error fetching satellite image: {str(e)}")

def analyze_with_ai(image_url, image_data):
    """Use Google Gemini API (FREE tier) to analyze the satellite image"""
    if not GEMINI_API_KEY or GEMINI_API_KEY == 'your-gemini-api-key-here':
        # Fallback: Return mock data for testing
        return {
            'detected': False,
            'panel_count': 0,
            'estimated_power': 'N/A',
            'system_size': 'N/A',
            'confidence': 'N/A',
            'explanation': 'Google Gemini API key not configured. Please set GEMINI_API_KEY in your .env file. Get it FREE from: https://aistudio.google.com/app/apikey',
            'raw_response': ''
        }
    
    try:
        # Prepare the image
        if image_data:
            image_base64 = base64.b64encode(image_data).decode('utf-8')
        else:
            # If we have a URL, fetch it
            img_response = requests.get(image_url)
            image_data = img_response.content
            image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        # Create the prompt for bounding box detection
        prompt = """Analyze this satellite image and detect solar panel installations.

IMPORTANT: The image is a 256x256 pixel satellite tile. For each solar panel installation you find, provide:
1. Bounding box coordinates in NORMALIZED format (0.0 to 1.0 range)
2. Power estimate in kW
3. Size category
4. Confidence level

Use this EXACT format for your response:

COUNT: [number of installations]
BBOX 1: x_min=[0.0-1.0], y_min=[0.0-1.0], x_max=[0.0-1.0], y_max=[0.0-1.0], power=[X]kW, size=[Small/Medium/Large], description=[brief location]
BBOX 2: x_min=[0.0-1.0], y_min=[0.0-1.0], x_max=[0.0-1.0], y_max=[0.0-1.0], power=[X]kW, size=[Small/Medium/Large], description=[brief location]
(repeat for each installation)
CONFIDENCE: [High/Medium/Low]
EXPLANATION: [brief explanation of what you see]

Example output:
COUNT: 2
BBOX 1: x_min=0.25, y_min=0.30, x_max=0.35, y_max=0.40, power=5kW, size=Medium residential, description=rooftop installation
BBOX 2: x_min=0.60, y_min=0.55, x_max=0.70, y_max=0.65, power=3kW, size=Small residential, description=south-facing roof
CONFIDENCE: High
EXPLANATION: Two solar panel arrays clearly visible on residential rooftops

Note: 
- x=0.0 is LEFT edge, x=1.0 is RIGHT edge
- y=0.0 is TOP edge, y=1.0 is BOTTOM edge
- Provide bounding box for EACH distinct solar panel installation you see
- If you see no solar panels, respond with COUNT: 0"""

        # Use Google Gemini API (FREE tier)
        # Use correct model names that are actually available
        # Try v1 endpoint first (newer), then v1beta
        models_to_try = [
            ("v1beta", "gemini-2.5-flash"),      # Latest and fastest
            ("v1beta", "gemini-2.0-flash"),     # Alternative
            ("v1beta", "gemini-2.5-pro"),        # More capable
            ("v1", "gemini-2.5-flash"),          # Try v1 endpoint
        ]
        
        result_text = None
        last_error = None
        
        for api_version, model_name in models_to_try:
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
                        "maxOutputTokens": 500
                    }
                }
                
                response = requests.post(gemini_url, json=payload, timeout=30)
                
                if response.status_code == 200:
                    result_data = response.json()
                    result_text = result_data['candidates'][0]['content']['parts'][0]['text']
        
                    # DEBUG: Print AI response to see actual format
                    print(f"\n{'='*60}")
                    print(f"AI RESPONSE (first 500 chars):")
                    print(f"{'='*60}")
                    print(result_text[:500])
                    print(f"{'='*60}\n")
        
                    print(f"Successfully used model: {model_name} (API {api_version})")
                    break
                else:
                    error_data = response.json() if response.text else {}
                    error_msg = error_data.get('error', {}).get('message', response.text)
                    last_error = f"Model {model_name} ({api_version}): {error_msg}"
                    print(f"Model {model_name} ({api_version}) failed: {error_msg}")
                    continue
                    
            except Exception as e:
                last_error = f"Model {model_name} ({api_version}): {str(e)}"
                print(f"Error with model {model_name} ({api_version}): {str(e)}")
                continue
        
        if not result_text:
            # Provide helpful error messages
            if last_error and ('API key not valid' in last_error or 'API_KEY_INVALID' in last_error):
                raise ValueError(
                    "Invalid Google Gemini API key. Please check your .env file.\n"
                    "1. Get a FREE API key from: https://aistudio.google.com/app/apikey\n"
                    "2. Make sure your .env file has: GEMINI_API_KEY=AIza...your-actual-key\n"
                    "3. Restart the server after updating .env"
                )
            else:
                raise Exception(f"All Gemini models failed. Last error: {last_error}")
        
        # Parse the response
        detected = 'YES' in result_text.upper() or 'COUNT:' in result_text.upper()
        
        # Extract count
        count_match = re.search(r'COUNT:\s*(\d+)', result_text, re.IGNORECASE)
        panel_count = int(count_match.group(1)) if count_match else (1 if detected else 0)
        
        # Extract power estimate (for backward compatibility)
        power_match = re.search(r'POWER:\s*([0-9.]+kW?)', result_text, re.IGNORECASE)
        estimated_power = power_match.group(1) if power_match else 'N/A'
        
        # Extract system size
        size_match = re.search(r'SIZE:\s*([^\n]+)', result_text, re.IGNORECASE)
        system_size = size_match.group(1).strip() if size_match else 'N/A'
        
        # Extract confidence
        conf_match = re.search(r'CONFIDENCE:\s*([^\n]+)', result_text, re.IGNORECASE)
        confidence = conf_match.group(1).strip() if conf_match else 'N/A'
        
        # Extract explanation
        expl_match = re.search(r'EXPLANATION:\s*([^\n]+(?:\n[^\n]+)*)', result_text, re.IGNORECASE)
        explanation = expl_match.group(1).strip() if expl_match else result_text
        
        return {
            'detected': detected,
            'panel_count': panel_count,
            'estimated_power': estimated_power,
            'system_size': system_size,
            'confidence': confidence,
            'explanation': explanation,
            'raw_response': result_text
        }
        
    except Exception as e:
        print(f"Error analyzing with AI: {str(e)}")
        return {
            'detected': False,
            'panel_count': 0,
            'estimated_power': 'N/A',
            'system_size': 'N/A',
            'confidence': 'N/A',
        }

def extract_panel_info(analysis_result):
    """Extract individual panel information with bounding boxes from AI response"""
    panels = []
    raw_response = analysis_result.get('raw_response', '')
    
    try:
        # Look for BBOX patterns with normalized coordinates
        # Pattern: BBOX N: x_min=0.XX, y_min=0.XX, x_max=0.XX, y_max=0.XX, power=XkW, size=..., description=...
        bbox_pattern = r'BBOX\s+\d+:\s*x_min=([\d.]+),\s*y_min=([\d.]+),\s*x_max=([\d.]+),\s*y_max=([\d.]+),\s*power=([\d.]+)kW?,\s*size=([^,]+),\s*description=([^\n]+)'
        matches = re.finditer(bbox_pattern, raw_response, re.IGNORECASE)
        
        for match in matches:
            try:
                x_min, y_min, x_max, y_max, power, size, description = match.groups()
                panels.append({
                    'x_min': float(x_min),
                    'y_min': float(y_min),
                    'x_max': float(x_max),
                    'y_max': float(y_max),
                    'power': f'{power}kW',
                    'size': size.strip(),
                    'location': description.strip()
                })
            except (ValueError, IndexError) as e:
                print(f"Error parsing bbox match: {e}")
                continue
    except Exception as e:
        print(f"Error in bbox pattern matching: {e}")
    
    # Fallback: Look for old INSTALLATION pattern if no BBOX found
    if not panels:
        try:
            installation_pattern = r'INSTALLATION\s+\d+:\s*([0-9.]+kW?)\s*-\s*([^-]+)\s*-\s*([^\n]+)'
            matches = re.finditer(installation_pattern, raw_response, re.IGNORECASE)
            
            for match in matches:
                try:
                    power, size, location = match.groups()
                    panels.append({
                        'power': power.strip(),
                        'size': size.strip(),
                        'location': location.strip()
                    })
                except (ValueError, IndexError) as e:
                    print(f"Error parsing installation match: {e}")
                    continue
        except Exception as e:
            print(f"Error in installation pattern matching: {e}")
    
    # If no structured data found but panels detected, create a single entry
    if not panels and analysis_result.get('detected', False):
        panels.append({
            'power': analysis_result.get('estimated_power', 'N/A'),
            'size': analysis_result.get('system_size', 'N/A'),
            'location': 'Location not specified'
        })
    
    return panels

def extract_bounding_boxes(explanation):
    """Extract bounding box coordinates from explanation text"""
    boxes = []
    
    # Look for coordinate patterns like "x: 100-300, y: 200-400"
    pattern = r'x:\s*(\d+)-(\d+),\s*y:\s*(\d+)-(\d+)'
    matches = re.finditer(pattern, explanation, re.IGNORECASE)
    
    for match in matches:
        x1, x2, y1, y2 = map(int, match.groups())
        boxes.append({
            'x': min(x1, x2),
            'y': min(y1, y2),
            'width': abs(x2 - x1),
            'height': abs(y2 - y1)
        })
    
    # If no boxes found but panels detected, create a default box
    if not boxes and 'panel' in explanation.lower():
        boxes.append({
            'x': 100,
            'y': 100,
            'width': 200,
            'height': 200
        })
    
    return boxes

def save_results(result_data):
    """Save results to a JSON file"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{RESULTS_DIR}/analysis_{timestamp}.json"
    
    with open(filename, 'w') as f:
        json.dump(result_data, f, indent=2)
    
    print(f"Results saved to {filename}")

if __name__ == '__main__':
    print("Starting Solar Panel Detection Server...")
    print("🌞 100% FREE VERSION - No paid APIs required!")
    print(f"Google Gemini API Key: {'Set ✓' if GEMINI_API_KEY else 'Not set (optional - get FREE key from https://aistudio.google.com/app/apikey)'}")
    print("\n✨ Using FREE services:")
    print("   - Leaflet.js + OpenStreetMap (maps)")
    print("   - Esri World Imagery (satellite)")
    print("   - Google Gemini API (AI analysis - FREE tier)")
    port = int(os.getenv('PORT', 5001))
    print(f"\n🚀 Server running on http://localhost:{port}")
    app.run(debug=True, port=port)

