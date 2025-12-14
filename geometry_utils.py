"""
Geometry utilities for buffer zones and area calculations
Handles coordinate transformations and spatial operations
"""
import math
from typing import Tuple, Dict, List
from shapely.geometry import Point, Polygon, box
from shapely.ops import transform
import pyproj
from functools import partial

from config import (
    BUFFER_RADIUS_PRIMARY,
    BUFFER_RADIUS_SECONDARY,
    SQ_METERS_PER_SQ_FEET,
    METERS_PER_DEGREE_LAT
)


def create_buffer_zone(lat: float, lon: float, radius_sqft: int) -> Tuple[Polygon, float]:
    """
    Create a circular buffer zone around a point
    
    Args:
        lat: Latitude in WGS84
        lon: Longitude in WGS84
        radius_sqft: Radius in square feet
    
    Returns:
        Polygon in WGS84 coordinates and radius in meters
    """
    # Convert sq ft to radius in meters
    # Area = π * r², so r = sqrt(Area / π)
    area_sqm = radius_sqft * SQ_METERS_PER_SQ_FEET
    radius_m = math.sqrt(area_sqm / math.pi)
    
    # Create a point in WGS84
    point = Point(lon, lat)
    
    # Project to UTM for accurate buffer
    # Use appropriate UTM zone based on longitude
    utm_zone = int((lon + 180) / 6) + 1
    utm_crs = f'+proj=utm +zone={utm_zone} +datum=WGS84'
    wgs84_crs = '+proj=longlat +datum=WGS84'
    
    project_to_utm = pyproj.Transformer.from_crs(
        wgs84_crs, utm_crs, always_xy=True
    ).transform
    project_to_wgs84 = pyproj.Transformer.from_crs(
        utm_crs, wgs84_crs, always_xy=True
    ).transform
    
    # Transform point to UTM, create buffer, transform back
    point_utm = transform(project_to_utm, point)
    buffer_utm = point_utm.buffer(radius_m)
    buffer_wgs84 = transform(project_to_wgs84, buffer_utm)
    
    return buffer_wgs84, radius_m


def latlon_to_tile(lat: float, lon: float, zoom: int) -> Tuple[int, int]:
    """
    Convert lat/lon to tile coordinates at given zoom level
    
    Args:
        lat: Latitude
        lon: Longitude
        zoom: Zoom level
    
    Returns:
        (tile_x, tile_y) coordinates
    """
    lat_rad = math.radians(lat)
    n = 2.0 ** zoom
    xtile = int((lon + 180.0) / 360.0 * n)
    ytile = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)
    return xtile, ytile


def tile_to_latlon_bounds(tile_x: int, tile_y: int, zoom: int) -> Dict[str, float]:
    """
    Get lat/lon bounds of a tile
    
    Args:
        tile_x: Tile X coordinate
        tile_y: Tile Y coordinate
        zoom: Zoom level
    
    Returns:
        Dictionary with north, south, east, west bounds
    """
    n = 2.0 ** zoom
    
    lon_min = (tile_x / n) * 360.0 - 180.0
    lon_max = ((tile_x + 1) / n) * 360.0 - 180.0
    
    def tile_to_lat(y, z):
        n = 2.0 ** z
        lat_rad = math.atan(math.sinh(math.pi * (1 - 2 * y / n)))
        return math.degrees(lat_rad)
    
    lat_min = tile_to_lat(tile_y + 1, zoom)
    lat_max = tile_to_lat(tile_y, zoom)
    
    return {
        'north': lat_max,
        'south': lat_min,
        'east': lon_max,
        'west': lon_min
    }


def pixel_to_latlon(tile_x: int, tile_y: int, zoom: int, 
                    pixel_x: float, pixel_y: float, 
                    tile_size: int = 256) -> Tuple[float, float]:
    """
    Convert pixel coordinates within a tile to lat/lon
    
    Args:
        tile_x: Tile X coordinate
        tile_y: Tile Y coordinate
        zoom: Zoom level
        pixel_x: Pixel X position (0-tile_size)
        pixel_y: Pixel Y position (0-tile_size)
        tile_size: Size of tile in pixels
    
    Returns:
        (latitude, longitude)
    """
    # Normalize pixel coordinates to 0-1
    normalized_x = pixel_x / tile_size
    normalized_y = pixel_y / tile_size
    
    bounds = tile_to_latlon_bounds(tile_x, tile_y, zoom)
    
    # Interpolate
    lat = bounds['north'] - (normalized_y * (bounds['north'] - bounds['south']))
    lon = bounds['west'] + (normalized_x * (bounds['east'] - bounds['west']))
    
    return lat, lon


def bbox_to_polygon(bbox: Dict, tile_x: int, tile_y: int, zoom: int, 
                    tile_size: int = 256) -> Polygon:
    """
    Convert normalized bounding box to WGS84 polygon
    
    Args:
        bbox: Dictionary with x_min, y_min, x_max, y_max (normalized 0-1)
        tile_x: Tile X coordinate
        tile_y: Tile Y coordinate
        zoom: Zoom level
        tile_size: Tile size in pixels
    
    Returns:
        Shapely Polygon in WGS84 coordinates
    """
    # Convert normalized coordinates to pixels
    x_min_px = bbox['x_min'] * tile_size
    y_min_px = bbox['y_min'] * tile_size
    x_max_px = bbox['x_max'] * tile_size
    y_max_px = bbox['y_max'] * tile_size
    
    # Get corner coordinates
    lat_min, lon_min = pixel_to_latlon(tile_x, tile_y, zoom, x_min_px, y_max_px, tile_size)
    lat_max, lon_max = pixel_to_latlon(tile_x, tile_y, zoom, x_max_px, y_min_px, tile_size)
    
    # Create polygon (lon, lat order for Shapely)
    return box(lon_min, lat_min, lon_max, lat_max)


def calculate_panel_area_sqm(bbox: Dict, tile_x: int, tile_y: int, 
                             zoom: int, tile_size: int = 256) -> float:
    """
    Calculate the area of a panel bounding box in square meters
    
    Args:
        bbox: Dictionary with x_min, y_min, x_max, y_max (normalized)
        tile_x: Tile X coordinate
        tile_y: Tile Y coordinate
        zoom: Zoom level
        tile_size: Tile size in pixels
    
    Returns:
        Area in square meters
    """
    polygon = bbox_to_polygon(bbox, tile_x, tile_y, zoom, tile_size)
    
    # Project to appropriate UTM zone for area calculation
    centroid = polygon.centroid
    lon = centroid.x
    
    utm_zone = int((lon + 180) / 6) + 1
    utm_crs = f'+proj=utm +zone={utm_zone} +datum=WGS84'
    wgs84_crs = '+proj=longlat +datum=WGS84'
    
    project_to_utm = pyproj.Transformer.from_crs(
        wgs84_crs, utm_crs, always_xy=True
    ).transform
    
    polygon_utm = transform(project_to_utm, polygon)
    
    return polygon_utm.area  # in square meters


def check_bbox_buffer_overlap(bbox: Dict, buffer_zone: Polygon, 
                               tile_x: int, tile_y: int, zoom: int,
                               tile_size: int = 256) -> Tuple[float, float]:
    """
    Check overlap between bounding box and buffer zone
    
    Args:
        bbox: Bounding box dictionary (normalized coordinates)
        buffer_zone: Buffer zone polygon in WGS84
        tile_x: Tile X coordinate
        tile_y: Tile Y coordinate
        zoom: Zoom level
        tile_size: Tile size in pixels
    
    Returns:
        (overlap_area_sqm, overlap_percentage)
    """
    bbox_polygon = bbox_to_polygon(bbox, tile_x, tile_y, zoom, tile_size)
    
    if not bbox_polygon.intersects(buffer_zone):
        return 0.0, 0.0
    
    intersection = bbox_polygon.intersection(buffer_zone)
    
    # Calculate area in square meters
    centroid = intersection.centroid
    lon = centroid.x
    
    utm_zone = int((lon + 180) / 6) + 1
    utm_crs = f'+proj=utm +zone={utm_zone} +datum=WGS84'
    wgs84_crs = '+proj=longlat +datum=WGS84'
    
    project_to_utm = pyproj.Transformer.from_crs(
        wgs84_crs, utm_crs, always_xy=True
    ).transform
    
    intersection_utm = transform(project_to_utm, intersection)
    bbox_utm = transform(project_to_utm, bbox_polygon)
    
    overlap_area = intersection_utm.area
    bbox_area = bbox_utm.area
    
    overlap_percentage = (overlap_area / bbox_area * 100) if bbox_area > 0 else 0.0
    
    return overlap_area, overlap_percentage


def get_meters_per_pixel(lat: float, zoom: int, tile_size: int = 256) -> float:
    """
    Calculate meters per pixel at given latitude and zoom level
    
    Args:
        lat: Latitude
        zoom: Zoom level
        tile_size: Tile size in pixels
    
    Returns:
        Meters per pixel
    """
    # Earth circumference at equator in meters
    earth_circumference = 40075016.686
    
    # Meters per pixel at equator
    meters_per_pixel_equator = earth_circumference / (tile_size * (2 ** zoom))
    
    # Adjust for latitude
    meters_per_pixel = meters_per_pixel_equator * math.cos(math.radians(lat))
    
    return meters_per_pixel
