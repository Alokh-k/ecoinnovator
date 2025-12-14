"""
Configuration settings for EcoInnovators Solar Panel Detection System
Eliminates hardcoded values and provides centralized configuration
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')

# Buffer Zone Configuration (Competition Requirements)
BUFFER_RADIUS_PRIMARY = 1200  # sq ft
BUFFER_RADIUS_SECONDARY = 2400  # sq ft

# Image Settings
DEFAULT_ZOOM_LEVEL = 19  # High resolution for rooftop detection
IMAGE_TILE_SIZE = 256  # pixels (Esri tile size)
FETCH_TILE_GRID = 3  # Fetch 3x3 grid of tiles for better coverage

# Detection Settings
CONFIDENCE_THRESHOLD = 0.5  # Minimum confidence for positive detection
MIN_PANEL_AREA_SQM = 1.0  # Minimum panel area in square meters
MAX_PANEL_AREA_SQM = 500.0  # Maximum reasonable panel area

# QC Status Thresholds
QC_MIN_IMAGE_QUALITY = 0.6  # Minimum quality score for VERIFIABLE
QC_MAX_CLOUD_COVER = 0.3  # Maximum cloud cover percentage (30%)

# Geospatial Constants
EARTH_RADIUS_KM = 6371.0
METERS_PER_DEGREE_LAT = 111000.0  # Approximate meters per degree latitude
SQ_METERS_PER_SQ_FEET = 0.092903  # Conversion factor

# Image Sources
ESRI_SATELLITE_URL = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'
NOMINATIM_GEOCODE_URL = 'https://nominatim.openstreetmap.org/search'

# Output Settings
RESULTS_DIR = 'results'
ARTIFACTS_DIR = 'Artefacts'
PREDICTIONS_DIR = 'Prediction files'

# Model Settings (for competition compliance)
MODEL_NAME = 'Gemini API-based Detection'
MODEL_VERSION = '1.0'
MODEL_TYPE = 'API'  # or 'TRAINED' if using custom model

# Supported Gemini Models (in order of preference)
# Using free tier models - no Gemini Pro required
GEMINI_MODELS = [
    ("v1beta", "gemini-1.5-flash"),
    ("v1beta", "gemini-1.5-pro"),
    ("v1beta", "gemini-2.0-flash-exp"),
]

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = 'inference.log'

# Competition-specific
COMPETITION_NAME = 'EcoInnovators Ideathon 2026'
CHALLENGE_NAME = 'AI-Powered Rooftop PV Detection'
