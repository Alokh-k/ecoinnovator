#!/usr/bin/env python3
"""Test script to check AI bounding box response"""
import re

# Sample AI response to test regex parsing
sample_response = """
COUNT: 2
BBOX 1: x_min=0.25, y_min=0.30, x_max=0.35, y_max=0.40, power=5kW, size=Medium residential, description=rooftop installation
BBOX 2: x_min=0.60, y_min=0.55, x_max=0.70, y_max=0.65, power=3kW, size=Small residential, description=south-facing roof
CONFIDENCE: High
EXPLANATION: Two solar panel arrays clearly visible on residential rooftops
"""

# Test the regex pattern
bbox_pattern = r'BBOX\s+\d+:\s*x_min=([\d.]+),\s*y_min=([\d.]+),\s*x_max=([\d.]+),\s*y_max=([\d.]+),\s*power=([\d.]+)kW?,\s*size=([^,]+),\s*description=([^\n]+)'
matches = re.finditer(bbox_pattern, sample_response, re.IGNORECASE)

panels = []
for match in matches:
    x_min, y_min, x_max,y_max, power, size, description = match.groups()
    panel = {
        'x_min': float(x_min),
        'y_min': float(y_min),
        'x_max': float(x_max),
        'y_max': float(y_max),
        'power': f'{power}kW',
        'size': size.strip(),
        'location': description.strip()
    }
    panels.append(panel)
    print(f"Parsed panel: {panel}")

print(f"\nTotal panels parsed: {len(panels)}")
if panels:
    print("✓ Regex parsing works correctly!")
else:
    print("✗ Regex parsing failed!")
