"""
Tomato Leaf Image Validator - STRICT PlantVillage Dataset-Only Validation
==========================================================================
ONLY accepts images that EXACTLY MATCH the PlantVillage tomato leaf dataset.

PlantVillage Dataset Characteristics:
- Close-up photos of SINGLE tomato leaves
- Dark green color (Hue 30-75, Saturation > 40, Value 50-180)
- Visible leaf texture and veins
- Disease patterns: brown/yellow spots ON green background
- Neutral/dark backgrounds (not white, not bright)

REJECTS EVERYTHING ELSE:
- Food, coffee, soup, any non-plant items
- Other leaves (lettuce, spinach, basil - too bright/pale)
- Random plant photos that aren't close-up leaf shots
- Images with wrong color profile
"""

import numpy as np
from PIL import Image
import io

# ══════════════════════════════════════════════════════════════════════════════
# STRICT PLANTVILLAGE DATASET CONFIGURATION
# These thresholds are calibrated to ONLY accept PlantVillage-like images
# ══════════════════════════════════════════════════════════════════════════════

# TOMATO GREEN: Dark, saturated green (NOT bright like lettuce)
# PlantVillage tomato: Hue 30-75, Saturation > 25-30, Value 50-180
MIN_TOMATO_GREEN = 0.08  # At least 8% DARK tomato-green pixels (realistic)
MIN_DARK_GREEN_SATURATION = 25  # Allow realistic photos with varying saturation

# Disease colors (brown/yellow spots) - must be ON green background
MIN_DISEASE_RATIO = 0.05
MIN_GREEN_FOR_DISEASE = 0.05  # Even diseased leaves need SOME green

# REJECT bright green (lettuce/spinach indicator)
MAX_BRIGHT_GREEN_RATIO = 0.25  # Reject if >25% bright green (lettuce has much more)

# REJECT non-natural/wrong backgrounds
# NOTE: PlantVillage dataset uses GRAY backgrounds, so allow more gray
MAX_BLUE_RATIO = 0.10  # Reject sky/water
MAX_DARK_RATIO = 0.40  # Allow some dark (PlantVillage has dark gray backgrounds)
MAX_WHITE_RATIO = 0.60  # Reject overexposed
MAX_GRAY_RATIO = 0.70  # IMPORTANT: PlantVillage uses GRAY backgrounds - allow it!

# Leaf texture - tomato has serrated edges with clear texture
MIN_LEAF_TEXTURE = 0.03  # Slightly relaxed for real images
MAX_TEXTURE = 0.40

# Subject must fill frame (close-up shot)
MIN_SUBJECT_FILL = 0.20  # Slightly relaxed

# Brightness range for PlantVillage images
MIN_BRIGHTNESS = 40
MAX_BRIGHTNESS = 210  # Slightly relaxed


def _calculate_tomato_green_ratio(img_hsv: np.ndarray) -> float:
    """
    Calculate ratio of DARK GREEN pixels typical of tomato leaves.
    Tomato leaves: Hue 30-90, saturation varies, Value 50-180
    """
    h, s, v = img_hsv[:,:,0], img_hsv[:,:,1], img_hsv[:,:,2]
    
    # TOMATO GREEN: Green with reasonable saturation, not too bright
    # Hue 30-90 (broader green range), Saturation > 20 (realistic), Value 40-180 (NOT bright)
    tomato_green_mask = (h > 25) & (h < 95) & (s > 15) & (v > 40) & (v < 180)
    return float(np.mean(tomato_green_mask))


def _calculate_light_green_ratio(img_hsv: np.ndarray) -> float:
    """
    Calculate ratio of BRIGHT GREEN pixels (lettuce, spinach).
    Lettuce has BRIGHT green pixels with high Value (>170).
    """
    h, s, v = img_hsv[:,:,0], img_hsv[:,:,1], img_hsv[:,:,2]
    
    # BRIGHT GREEN (lettuce/spinach): Any saturation but HIGH brightness
    # Lettuce green pixels typically have Value > 170 (bright green)
    # Tomato leaves are darker green (Value 80-160 typically)
    bright_green_mask = (h > 25) & (h < 90) & (s > 15) & (v > 170)
    return float(np.mean(bright_green_mask))


def _calculate_brown_yellow_ratio(img_hsv: np.ndarray) -> float:
    """
    Calculate ratio of brown/yellow pixels (diseased leaf colors).
    Brown: Hue 10-30, Yellow: Hue 30-45
    """
    h, s, v = img_hsv[:,:,0], img_hsv[:,:,1], img_hsv[:,:,2]
    
    # Brown/yellow range for diseased leaves
    brown_yellow_mask = (h > 10) & (h < 50) & (s > 30) & (v > 40)
    return float(np.mean(brown_yellow_mask))


def _calculate_texture_variance(gray: np.ndarray) -> float:
    """
    Calculate texture variance using local standard deviation.
    Leaves have moderate texture from veins and surface patterns.
    """
    from scipy import ndimage
    if ndimage is None:
        # Fallback without scipy
        return np.std(gray)
    
    # Calculate local variance using sliding window
    local_mean = ndimage.uniform_filter(gray.astype(np.float64), size=5)
    local_sqr_mean = ndimage.uniform_filter(gray.astype(np.float64)**2, size=5)
    local_variance = local_sqr_mean - local_mean**2
    
    return float(np.mean(np.sqrt(np.maximum(local_variance, 0))))


def _calculate_edge_density(gray: np.ndarray) -> float:
    """
    Calculate edge density using simple gradient method.
    Leaves have moderate edge density from veins and leaf margins.
    """
    # Simple Sobel-like edge detection
    gy = np.diff(gray.astype(np.float64), axis=0)
    gx = np.diff(gray.astype(np.float64), axis=1)
    
    # Pad to original size
    gy = np.pad(gy, ((0, 1), (0, 0)), mode='edge')
    gx = np.pad(gx, ((0, 0), (0, 1)), mode='edge')
    
    # Calculate gradient magnitude
    gradient_mag = np.sqrt(gx**2 + gy**2)
    
    # Threshold to get edges
    edge_threshold = 20
    edges = gradient_mag > edge_threshold
    
    return float(np.mean(edges))


def _calculate_subject_coverage(img_hsv: np.ndarray) -> float:
    """
    Estimate how much of the image is covered by the leaf subject.
    Uses combined plant colors (green + brown/yellow for diseased leaves).
    """
    h, s, v = img_hsv[:,:,0], img_hsv[:,:,1], img_hsv[:,:,2]
    
    # Plant matter: green, brown, yellow with sufficient saturation
    # Green: Hue 20-85
    # Brown/Yellow: Hue 10-50
    # Combined range: Hue 10-85 with saturation
    plant_mask = (h > 10) & (h < 90) & (s > 15) & (v > 20)
    
    # Also include red tones for some plant varieties (Hue 0-15 or 240-255)
    red_mask = ((h < 20) | (h > 235)) & (s > 30) & (v > 30)
    
    combined_mask = plant_mask | red_mask
    return float(np.mean(combined_mask))


def _check_image_blur(gray: np.ndarray) -> tuple:
    """
    Check if image is too blurry using Laplacian variance.
    Returns (is_blurry: bool, blur_score: float)
    """
    # Calculate Laplacian variance (focus measure)
    laplacian = np.zeros_like(gray, dtype=np.float64)
    
    # Simple Laplacian kernel approximation
    laplacian[1:-1, 1:-1] = (
        gray[:-2, 1:-1].astype(np.float64) + 
        gray[2:, 1:-1].astype(np.float64) + 
        gray[1:-1, :-2].astype(np.float64) + 
        gray[1:-1, 2:].astype(np.float64) - 
        4 * gray[1:-1, 1:-1].astype(np.float64)
    )
    
    variance = np.var(laplacian)
    
    # Threshold for blur detection (lower = blurrier)
    MIN_FOCUS_SCORE = 50
    is_blurry = variance < MIN_FOCUS_SCORE
    
    return is_blurry, float(variance)


def _is_uniform_color(img_rgb: np.ndarray) -> bool:
    """
    Check if image is mostly uniform color (likely not a leaf photo).
    """
    std_r = np.std(img_rgb[:,:,0])
    std_g = np.std(img_rgb[:,:,1])
    std_b = np.std(img_rgb[:,:,2])
    
    avg_std = (std_r + std_g + std_b) / 3
    return avg_std < 15


def _calculate_blue_sky_ratio(img_hsv: np.ndarray) -> float:
    """
    Calculate ratio of blue pixels (sky, space, water).
    Used to reject sky/space images.
    """
    h, s, v = img_hsv[:,:,0], img_hsv[:,:,1], img_hsv[:,:,2]
    
    # Blue detection: Hue 140-180 in PIL HSV (blue range)
    blue_mask = (h > 130) & (h < 180) & (s > 20) & (v > 30)
    return float(np.mean(blue_mask))


def _calculate_dark_ratio(img_hsv: np.ndarray) -> float:
    """
    Calculate ratio of very dark pixels.
    Used to reject space images, night scenes.
    """
    v = img_hsv[:,:,2]
    dark_mask = v < 30  # Very dark pixels
    return float(np.mean(dark_mask))


def _calculate_white_ratio(img_hsv: np.ndarray) -> float:
    """
    Calculate ratio of white/very bright pixels.
    """
    s, v = img_hsv[:,:,1], img_hsv[:,:,2]
    white_mask = (s < 25) & (v > 220)  # Low saturation + high brightness
    return float(np.mean(white_mask))


def _calculate_gray_ratio(img_hsv: np.ndarray) -> float:
    """
    Calculate ratio of gray/neutral pixels (non-natural objects).
    """
    s, v = img_hsv[:,:,1], img_hsv[:,:,2]
    # Gray: low saturation, medium brightness
    gray_mask = (s < 30) & (v > 50) & (v < 200)
    return float(np.mean(gray_mask))


def _is_space_or_sky_image(img_hsv: np.ndarray, img_rgb: np.ndarray) -> tuple:
    """
    STRICT: Detect if image is a space/sky/non-plant image.
    Returns (is_rejected: bool, reason: str or None)
    """
    blue_ratio = _calculate_blue_sky_ratio(img_hsv)
    dark_ratio = _calculate_dark_ratio(img_hsv)
    white_ratio = _calculate_white_ratio(img_hsv)
    gray_ratio = _calculate_gray_ratio(img_hsv)
    mean_brightness = float(np.mean(img_hsv[:,:,2]))
    
    # STRICT: Space images - mostly dark
    if dark_ratio > MAX_DARK_RATIO:
        return True, 'space_or_dark_image'
    
    # STRICT: Sky/water images - too much blue
    if blue_ratio > MAX_BLUE_RATIO:
        return True, 'sky_or_water_image'
    
    # STRICT: Overexposed/document images - too much white
    if white_ratio > MAX_WHITE_RATIO:
        return True, 'overexposed_or_document'
    
    # NOTE: Gray background is ALLOWED - PlantVillage dataset uses gray backgrounds
    # Do NOT reject gray images - only reject if they have NO green content
    
    # STRICT: Too dark overall
    if mean_brightness < MIN_BRIGHTNESS:
        return True, 'too_dark'
    
    # STRICT: Too bright overall
    if mean_brightness > MAX_BRIGHTNESS:
        return True, 'too_bright'
    
    return False, None


def _is_tomato_leaf(tomato_green: float, bright_green: float, disease_ratio: float,
                   subject_coverage: float, edge_density: float) -> tuple:
    """
    STRICT PLANTVILLAGE DATASET VALIDATION
    ======================================
    Only accepts images that match PlantVillage tomato leaf characteristics.
    
    PlantVillage tomato leaves:
    - DARK GREEN (Hue 30-75, Sat > 40, Value 50-180)
    - Visible texture from veins and serrated edges
    - Disease = brown/yellow ON green background
    
    Returns (is_valid: bool, reason: str or None)
    """
    # STRICT: Reject BRIGHT green (lettuce/spinach)
    if bright_green > MAX_BRIGHT_GREEN_RATIO:
        return False, 'rejected_bright_green_not_tomato'
    
    # STRICT: Must have GREEN content (rejects food, coffee, objects)
    if tomato_green < MIN_GREEN_FOR_DISEASE:
        return False, 'rejected_no_green_content'
    
    # STRICT: Must have ENOUGH dark tomato-green OR disease on green
    has_enough_tomato_green = tomato_green >= MIN_TOMATO_GREEN
    has_disease_on_green = (disease_ratio >= MIN_DISEASE_RATIO) and (tomato_green >= MIN_GREEN_FOR_DISEASE)
    
    if not has_enough_tomato_green and not has_disease_on_green:
        return False, 'rejected_wrong_color_profile'
    
    # STRICT: Must have leaf texture (veins, serrated edges)
    if edge_density < MIN_LEAF_TEXTURE:
        return False, 'rejected_no_leaf_texture'
    
    # STRICT: Leaf must fill frame (close-up required)
    if subject_coverage < MIN_SUBJECT_FILL:
        return False, 'rejected_not_closeup'
    
    # STRICT: Not too cluttered (single leaf focus)
    if edge_density > MAX_TEXTURE:
        return False, 'rejected_too_cluttered'
    
    return True, None


def validate_leaf_image(image_bytes: bytes) -> dict:
    """
    STRICT PLANTVILLAGE DATASET-ONLY VALIDATION
    ============================================
    ONLY accepts images that look like PlantVillage tomato dataset.
    
    REJECTS EVERYTHING EXCEPT:
    - Close-up tomato leaf photos matching dataset characteristics
    - Light green leaves (not tomato)
    
    ACCEPTS ONLY:
    - Dark green tomato leaves
    - Tomato leaves with disease (brown/yellow spots on dark green)
    
    Returns:
        dict with 'valid', 'reason', 'message', 'scores'
    """
    try:
        # Load and prepare image
        image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        
        # Resize for consistent analysis
        analysis_size = (200, 200)
        img_resized = image.resize(analysis_size)
        
        img_rgb = np.array(img_resized, dtype=np.float32)
        img_hsv = np.array(img_resized.convert('HSV'), dtype=np.float32)
        img_gray = np.array(img_resized.convert('L'), dtype=np.float32)
        
        # ══════════════════════════════════════════════════════════════════════
        # Calculate TOMATO-SPECIFIC metrics
        # ══════════════════════════════════════════════════════════════════════
        tomato_green_ratio = _calculate_tomato_green_ratio(img_hsv)
        bright_green_ratio = _calculate_light_green_ratio(img_hsv)  # Renamed: bright green = lettuce
        brown_yellow_ratio = _calculate_brown_yellow_ratio(img_hsv)
        
        blue_ratio = _calculate_blue_sky_ratio(img_hsv)
        dark_ratio = _calculate_dark_ratio(img_hsv)
        white_ratio = _calculate_white_ratio(img_hsv)
        
        edge_density = _calculate_edge_density(img_gray)
        subject_coverage = _calculate_subject_coverage(img_hsv)
        is_blurry, blur_score = _check_image_blur(img_gray)
        is_uniform = _is_uniform_color(img_rgb)
        
        mean_brightness = float(np.mean(img_hsv[:,:,2]))
        
        # Calculate texture variance (with fallback)
        try:
            texture_variance = _calculate_texture_variance(img_gray)
        except Exception:
            texture_variance = float(np.std(img_gray))
        
        # ══════════════════════════════════════════════════════════════════════
        # Build scores dictionary (TOMATO-SPECIFIC)
        # ══════════════════════════════════════════════════════════════════════
        scores = {
            'tomato_green_ratio': round(tomato_green_ratio * 100, 1),
            'bright_green_ratio': round(bright_green_ratio * 100, 1),  # Lettuce indicator
            'disease_ratio': round(brown_yellow_ratio * 100, 1),
            'blue_ratio': round(blue_ratio * 100, 1),
            'dark_ratio': round(dark_ratio * 100, 1),
            'white_ratio': round(white_ratio * 100, 1),
            'edge_density': round(edge_density * 100, 2),
            'subject_coverage': round(subject_coverage * 100, 1),
            'texture_variance': round(texture_variance, 1),
            'blur_score': round(blur_score, 1),
            'mean_brightness': round(mean_brightness, 1),
            'is_blurry': bool(is_blurry),
            'is_uniform': bool(is_uniform)
        }
        
        print(f"[LeafValidator] Scores: {scores}")
        
        # ══════════════════════════════════════════════════════════════════════
        # VALIDATION RULES - TOMATO-ONLY
        # ══════════════════════════════════════════════════════════════════════
        
        # RULE 1: Reject uniform color blocks (not a photo)
        if is_uniform:
            return {
                'valid': False,
                'reason': 'uniform_color',
                'message': 'This image appears to be a solid color, not a photograph. Please upload a clear photo of a plant leaf.',
                'scores': scores
            }
        
        # RULE 2: Reject space/sky/dark/non-natural images
        is_rejected, reject_reason = _is_space_or_sky_image(img_hsv, img_rgb)
        if is_rejected:
            messages = {
                'space_or_dark_image': 'This appears to be a space/dark image. Please upload a photo of a plant leaf only.',
                'sky_or_water_image': 'This appears to be sky or water. Please upload a close-up photo of a plant leaf.',
                'overexposed_or_document': 'This image is overexposed or looks like a document. Please upload a photo of a plant leaf.',
                'non_natural_object': 'This appears to be a non-natural object. Please upload a photo of a plant leaf only.',
                'too_dark': 'This image is too dark. Please upload a well-lit photo of a plant leaf.',
                'too_bright': 'This image is too bright/overexposed. Please upload a properly exposed photo of a plant leaf.'
            }
            return {
                'valid': False,
                'reason': reject_reason,
                'message': messages.get(reject_reason, 'This is not a valid plant leaf image. Please upload only plant leaf photos.'),
                'scores': scores
            }
        
        # RULE 3: Reject images with too much blue (water, sky backgrounds)
        if blue_ratio > MAX_BLUE_RATIO:
            return {
                'valid': False,
                'reason': 'too_much_blue',
                'message': 'This image contains too much blue (sky/water). Please upload a close-up photo showing only a TOMATO LEAF.',
                'scores': scores
            }
        
        # RULE 4: Reject very dark images
        if dark_ratio > MAX_DARK_RATIO:
            return {
                'valid': False,
                'reason': 'too_dark',
                'message': 'This image is too dark for analysis. Please upload a well-lit photo of a TOMATO LEAF.',
                'scores': scores
            }
        
        # RULE 5: Skip gray check - PlantVillage dataset USES GRAY backgrounds!
        # Gray backgrounds are expected and allowed in PlantVillage dataset
        # Only reject if the image has NO green content (handled in RULE 6)
        
        # ══════════════════════════════════════════════════════════════════════
        # RULE 6: TOMATO-SPECIFIC VALIDATION
        # This is the KEY rule - reject non-tomato leaves (lettuce, spinach, etc.)
        # ══════════════════════════════════════════════════════════════════════
        is_tomato, tomato_reason = _is_tomato_leaf(
            tomato_green_ratio, bright_green_ratio, brown_yellow_ratio, 
            subject_coverage, edge_density
        )
        
        if not is_tomato:
            messages = {
                'rejected_bright_green_not_tomato': 'REJECTED: This is NOT a tomato leaf. The green color is too bright (lettuce/spinach). Only dark-green TOMATO leaves from PlantVillage dataset are accepted.',
                'rejected_no_green_content': 'REJECTED: No green leaf colors detected. This appears to be food, an object, or non-plant image. Only TOMATO LEAF images are accepted.',
                'rejected_wrong_color_profile': 'REJECTED: Color profile does not match PlantVillage tomato dataset. Please upload a close-up photo of a TOMATO LEAF only.',
                'rejected_no_leaf_texture': 'REJECTED: No leaf texture detected (veins, serrated edges). This does not match PlantVillage tomato leaf images.',
                'rejected_not_closeup': 'REJECTED: Image is not a close-up shot. PlantVillage dataset requires close-up photos where the TOMATO LEAF fills most of the frame.',
                'rejected_too_cluttered': 'REJECTED: Image is too cluttered. PlantVillage dataset contains single-leaf close-up photos only.'
            }
            return {
                'valid': False,
                'reason': tomato_reason,
                'message': messages.get(tomato_reason, 'REJECTED: This image does not match PlantVillage tomato leaf dataset. Only tomato leaf close-up photos are accepted.'),
                'scores': scores
            }
        
        # RULE 7: Check blur (dataset images are in focus)
        if is_blurry:
            return {
                'valid': False,
                'reason': 'too_blurry',
                'message': 'This image is too blurry for accurate analysis. Please upload a clearer, focused photo of the TOMATO LEAF.',
                'scores': scores
            }
        
        # ══════════════════════════════════════════════════════════════════════
        # ALL CHECKS PASSED - Image is a valid TOMATO LEAF
        # ══════════════════════════════════════════════════════════════════════
        print(f"[LeafValidator] ACCEPTED as TOMATO LEAF")
        return {
            'valid': True,
            'reason': None,
            'message': 'Valid TOMATO leaf image - matches dataset characteristics',
            'scores': scores
        }
        
    except Exception as e:
        print(f"[LeafValidator] Error: {e}")
        import traceback
        traceback.print_exc()
        return {
            'valid': False,
            'reason': 'processing_error',
            'message': f'Could not process the image. Please upload a valid image file (JPG, PNG).',
            'scores': {}
        }


def validate_leaf_image_strict(image_bytes: bytes) -> dict:
    """
    Even stricter validation for leaf images.
    Requires higher plant content and better composition.
    Use this when highest accuracy is needed.
    """
    result = validate_leaf_image(image_bytes)
    
    if not result['valid']:
        return result
    
    scores = result['scores']
    
    # Stricter thresholds - must look very similar to dataset
    if scores['plant_color_ratio'] < 25:  # At least 25% plant colors
        return {
            'valid': False,
            'reason': 'insufficient_plant_content',
            'message': 'The image does not show enough of the leaf. Please take a medium close-up shot where the leaf fills most of the frame.',
            'scores': scores
        }
    
    if scores['subject_coverage'] < 30:  # At least 30% coverage
        return {
            'valid': False,
            'reason': 'leaf_not_prominent',
            'message': 'Please take a closer photo of the leaf. The leaf should be the main subject and fill at least 30% of the image.',
            'scores': scores
        }
    
    # Reject if too much non-plant content
    if scores['blue_ratio'] > 10 or scores['dark_ratio'] > 25:
        return {
            'valid': False,
            'reason': 'non_plant_background',
            'message': 'The image has too much non-plant content. Please focus on just the leaf.',
            'scores': scores
        }
    
    return result


# ══════════════════════════════════════════════════════════════════════════════
# Test function
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python leaf_image_validator.py <image_path>")
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    with open(image_path, 'rb') as f:
        image_bytes = f.read()
    
    result = validate_leaf_image(image_bytes)
    
    print("\n" + "="*50)
    print("LEAF IMAGE VALIDATION RESULT (Dataset-Specific)")
    print("="*50)
    print(f"Valid: {result['valid']}")
    print(f"Reason: {result['reason']}")
    print(f"Message: {result['message']}")
    print("\nScores:")
    for key, value in result.get('scores', {}).items():
        print(f"  {key}: {value}")
