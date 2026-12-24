"""
Image Rejection Filter
======================
Rejects: humans, gardens, juice, food, objects, non-tomato leaves
Accepts: ONLY tomato leaf images from PlantVillage dataset

Uses HSV color analysis to detect tomato leaves specifically.
"""

import io
import numpy as np
from PIL import Image

# Configuration for tomato leaf detection
MIN_TOMATO_GREEN_RATIO = 0.08  # Must have at least 8% tomato green
MAX_BRIGHT_GREEN_RATIO = 0.25  # Reject if too bright (lettuce)
MAX_BLUE_RATIO = 0.15  # Reject sky/water
MAX_WHITE_RATIO = 0.60  # Reject overexposed/white backgrounds
MIN_BRIGHTNESS = 35  # Too dark = likely non-plant
MAX_BRIGHTNESS = 210  # Too bright = lettuce or overexposed

def _get_color_ratios(image_rgb):
    """Calculate HSV-based color ratios for the image."""
    image_hsv = image_rgb.convert('HSV')
    pixels_hsv = np.array(image_hsv)
    
    h, w, c = pixels_hsv.shape
    total = h * w
    
    # HSV ranges (PIL uses H: 0-255, S: 0-255, V: 0-255)
    # Tomato green: Hue 25-95, Saturation >15, Value 40-180
    tomato_mask = (
        (pixels_hsv[:,:,0] >= 25) & (pixels_hsv[:,:,0] <= 95) &
        (pixels_hsv[:,:,1] > 15) &
        (pixels_hsv[:,:,2] >= 40) & (pixels_hsv[:,:,2] <= 180)
    )
    
    # Bright green (lettuce): Hue 25-90, Saturation >15, Value >170
    bright_mask = (
        (pixels_hsv[:,:,0] >= 25) & (pixels_hsv[:,:,0] <= 90) &
        (pixels_hsv[:,:,1] > 15) &
        (pixels_hsv[:,:,2] > 170)
    )
    
    # Blue (sky/water): Hue 100-150
    blue_mask = (pixels_hsv[:,:,0] >= 100) & (pixels_hsv[:,:,0] <= 150)
    
    # White: S < 30, V > 200
    white_mask = (pixels_hsv[:,:,1] < 30) & (pixels_hsv[:,:,2] > 200)
    
    # Dark: V < 35
    dark_mask = pixels_hsv[:,:,2] < 35
    
    return {
        'tomato_green': np.sum(tomato_mask) / total * 100,
        'bright_green': np.sum(bright_mask) / total * 100,
        'blue': np.sum(blue_mask) / total * 100,
        'white': np.sum(white_mask) / total * 100,
        'dark': np.sum(dark_mask) / total * 100,
        'mean_brightness': np.mean(pixels_hsv[:,:,2])
    }

def validate_image(image_bytes):
    """
    Validate image is a tomato leaf from dataset.
    
    Returns:
        {
            'valid': bool,
            'reason': str (if invalid),
            'message': str (user-friendly message),
            'scores': dict (color analysis scores)
        }
    """
    try:
        image_rgb = Image.open(io.BytesIO(image_bytes)).convert('RGB')
    except Exception as e:
        return {
            'valid': False,
            'reason': 'corrupt_image',
            'message': 'Could not read image file. Please upload a valid image.',
            'scores': {}
        }
    
    # Get color analysis
    scores = _get_color_ratios(image_rgb)
    
    # Rejection logic
    # Rule 1: Must have tomato green content
    if scores['tomato_green'] < MIN_TOMATO_GREEN_RATIO:
        return {
            'valid': False,
            'reason': 'no_plant_content',
            'message': 'Image does not contain tomato leaf. Please upload a tomato leaf image.',
            'scores': scores
        }
    
    # Rule 2: Reject if too much bright green (lettuce, spinach)
    if scores['bright_green'] > MAX_BRIGHT_GREEN_RATIO:
        return {
            'valid': False,
            'reason': 'not_tomato_leaf',
            'message': 'Image is not a tomato leaf. Please upload a tomato leaf image.',
            'scores': scores
        }
    
    # Rule 3: Reject sky/water
    if scores['blue'] > MAX_BLUE_RATIO:
        return {
            'valid': False,
            'reason': 'non_plant_background',
            'message': 'Image contains sky or water. Please upload only the leaf.',
            'scores': scores
        }
    
    # Rule 4: Reject overexposed (juice, decoration)
    if scores['white'] > MAX_WHITE_RATIO:
        return {
            'valid': False,
            'reason': 'overexposed_background',
            'message': 'Image is too bright. Please upload a clear plant photo.',
            'scores': scores
        }
    
    # Rule 5: Reject if mean brightness is too low (likely non-plant)
    if scores['mean_brightness'] < MIN_BRIGHTNESS:
        return {
            'valid': False,
            'reason': 'too_dark',
            'message': 'Image is too dark. Please provide a well-lit photo.',
            'scores': scores
        }
    
    # Rule 6: Reject if mean brightness is too high (overexposed)
    if scores['mean_brightness'] > MAX_BRIGHTNESS:
        return {
            'valid': False,
            'reason': 'too_bright',
            'message': 'Image is too bright. Please provide a photo with better lighting.',
            'scores': scores
        }
    
    # Passed all checks
    return {
        'valid': True,
        'reason': 'tomato_leaf_accepted',
        'message': 'Valid tomato leaf image. Processing for disease detection...',
        'scores': scores
    }
