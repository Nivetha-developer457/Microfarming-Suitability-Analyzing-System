"""
Healthy Tomato Leaf Baseline Validator
======================================
Compares uploaded leaf images against healthy tomato leaf characteristics
to ensure quality analysis and reject diseased/unhealthy reference images.
"""

import numpy as np
from PIL import Image
import io
import os

# 🍅 HEALTHY TOMATO LEAF CHARACTERISTICS (Data-driven standards)
HEALTHY_LEAF_PROFILE = {
    'green_ratio_min': 0.40,      # At least 40% should be healthy green
    'green_ratio_max': 0.95,      # But not completely green (edges, shadows)
    'hue_green_range': (20, 100), # Green hue range in HSV
    'saturation_min': 30,         # Moderate to high saturation (vibrant green)
    'value_min': 40,              # Not too dark
    'value_max': 230,             # Not overexposed
    'symmetry_threshold': 0.65,   # Some leaf symmetry
    'brown_spots_max': 0.15,      # Less than 15% brown/diseased areas
}

def analyze_healthy_baseline(image_bytes: bytes) -> dict:
    """
    🍅 ANALYZE if image shows a HEALTHY tomato leaf
    
    Returns detailed health metrics:
    - Green coverage
    - Color saturation
    - Presence of spots/damage
    - Overall health score (0-100%)
    """
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        img_resized = img.resize((200, 200))
        
        # Convert to HSV for color analysis
        img_hsv = img_resized.convert('HSV')
        hsv_array = np.array(img_hsv, dtype=np.float32)
        
        h, s, v = hsv_array[:,:,0], hsv_array[:,:,1], hsv_array[:,:,2]
        
        # ===== 1. GREEN COVERAGE ANALYSIS =====
        green_min, green_max = HEALTHY_LEAF_PROFILE['hue_green_range']
        green_mask = (
            (h >= green_min) & (h <= green_max) &
            (s >= HEALTHY_LEAF_PROFILE['saturation_min']) &
            (v >= HEALTHY_LEAF_PROFILE['value_min']) &
            (v <= HEALTHY_LEAF_PROFILE['value_max'])
        )
        green_ratio = np.mean(green_mask)
        
        # ===== 2. BROWN/DISEASED SPOT DETECTION =====
        # Brown spots: Hue 10-25 (red-brown range)
        brown_mask = ((h >= 10) & (h <= 25) & (s > 50))
        brown_ratio = np.mean(brown_mask)
        
        # Yellow spots: Hue 25-35 (yellowing from disease)
        yellow_mask = ((h >= 20) & (h <= 35) & (s > 40) & (v > 100))
        yellow_ratio = np.mean(yellow_mask)
        
        total_disease = brown_ratio + yellow_ratio
        
        # ===== 3. COLOR SATURATION (vivid/dull indicator) =====
        avg_saturation = np.mean(s)
        
        # ===== 4. BRIGHTNESS CHECK =====
        avg_brightness = np.mean(v)
        
        # ===== 5. UNIFORMITY CHECK (healthy leaves have even color) =====
        green_pixels = hsv_array[green_mask]
        if len(green_pixels) > 0:
            hue_std = np.std(green_pixels[:, 0])
            sat_std = np.std(green_pixels[:, 1])
            uniformity_score = max(0, 1 - (hue_std + sat_std) / 255)
        else:
            uniformity_score = 0
        
        # ===== 6. CALCULATE HEALTH SCORE =====
        scores = {
            'green_coverage': min(1.0, green_ratio / HEALTHY_LEAF_PROFILE['green_ratio_max']) * 100,
            'no_disease': max(0, (1 - (total_disease / HEALTHY_LEAF_PROFILE['brown_spots_max']))) * 100,
            'color_vibrancy': min(1.0, avg_saturation / 150) * 100,
            'optimal_brightness': min(1.0, avg_brightness / 150) * 100,
            'uniformity': uniformity_score * 100,
        }
        
        # Weighted health score
        health_score = (
            scores['green_coverage'] * 0.25 +
            scores['no_disease'] * 0.35 +      # Disease is most important
            scores['color_vibrancy'] * 0.15 +
            scores['optimal_brightness'] * 0.10 +
            scores['uniformity'] * 0.15
        )
        
        # ===== 7. HEALTH CLASSIFICATION =====
        if health_score >= 75:
            health_status = "✅ VERY HEALTHY"
            confidence = "High"
        elif health_score >= 55:
            health_status = "🟡 MODERATELY HEALTHY (Minor issues)"
            confidence = "Medium"
        elif health_score >= 35:
            health_status = "⚠️ UNHEALTHY (Visible disease)"
            confidence = "Low"
        else:
            health_status = "❌ SEVERELY DISEASED"
            confidence = "Very Low"
        
        return {
            'health_status': health_status,
            'health_score': round(health_score, 1),
            'confidence': confidence,
            'details': {
                'green_coverage': round(green_ratio * 100, 1),
                'brown_spots': round(brown_ratio * 100, 1),
                'yellow_spots': round(yellow_ratio * 100, 1),
                'total_disease_ratio': round(total_disease * 100, 1),
                'color_saturation': round(avg_saturation, 1),
                'brightness': round(avg_brightness, 1),
                'color_uniformity': round(uniformity_score * 100, 1),
            },
            'component_scores': scores,
            'recommendation': _get_recommendation(health_score, green_ratio, total_disease)
        }
        
    except Exception as e:
        return {
            'error': f'Analysis failed: {str(e)}',
            'health_score': 0
        }

def _get_recommendation(health_score, green_ratio, disease_ratio):
    """Generate recommendation based on health metrics"""
    
    if health_score >= 75:
        return "✅ This leaf is healthy! Safe for analysis. Model should detect disease patterns clearly."
    
    elif health_score >= 55:
        rec = "🟡 Leaf is mostly healthy but has minor issues:\n"
        if disease_ratio > 0.05:
            rec += "   - Some brown/yellow spots detected\n"
        if green_ratio < 0.45:
            rec += "   - Lower than optimal green coverage\n"
        rec += "   - Upload a clearer, healthier reference if possible"
        return rec
    
    elif health_score >= 35:
        rec = "⚠️ Leaf shows signs of disease. Not ideal as healthy reference:\n"
        if disease_ratio > 0.15:
            rec += "   - Significant brown/yellow spots present\n"
        if green_ratio < 0.35:
            rec += "   - Poor green coverage - may indicate disease\n"
        rec += "   - Try uploading a different, healthier leaf sample"
        return rec
    
    else:
        return "❌ Leaf is severely diseased. Cannot use as healthy baseline. Upload a truly healthy tomato leaf."

def validate_healthy_reference(image_bytes: bytes) -> dict:
    """
    🍅 STRICT VALIDATION: Only accept truly healthy leaves as reference
    
    Returns: {
        'is_valid': bool,
        'message': str,
        'analysis': dict
    }
    """
    analysis = analyze_healthy_baseline(image_bytes)
    
    if 'error' in analysis:
        return {
            'is_valid': False,
            'message': '❌ Could not analyze image',
            'analysis': analysis
        }
    
    health_score = analysis['health_score']
    disease_ratio = analysis['details']['total_disease_ratio']
    
    # Accept only truly healthy leaves (75%+ score)
    if health_score >= 75 and disease_ratio < 10:
        return {
            'is_valid': True,
            'message': '✅ Excellent healthy reference! This leaf can be used as a baseline.',
            'analysis': analysis
        }
    elif health_score >= 60 and disease_ratio < 15:
        return {
            'is_valid': True,
            'message': '⚠️ Acceptable reference (slightly imperfect, but usable for baseline)',
            'analysis': analysis
        }
    else:
        return {
            'is_valid': False,
            'message': f'❌ Not suitable as healthy reference (Score: {health_score}%, Disease: {disease_ratio}%)\n{analysis["recommendation"]}',
            'analysis': analysis
        }

def compare_with_healthy_reference(image_bytes: bytes, reference_bytes: bytes) -> dict:
    """
    Compare an uploaded leaf with a healthy reference leaf
    Returns how different the leaf is from healthy
    """
    try:
        uploaded_analysis = analyze_healthy_baseline(image_bytes)
        reference_analysis = analyze_healthy_baseline(reference_bytes)
        
        if 'error' in uploaded_analysis or 'error' in reference_analysis:
            return {'error': 'Could not analyze one or both images'}
        
        uploaded_score = uploaded_analysis['health_score']
        reference_score = reference_analysis['health_score']
        
        difference = reference_score - uploaded_score
        
        if difference < 5:
            comparison = "✅ Very similar to healthy leaf (almost identical condition)"
        elif difference < 15:
            comparison = "🟡 Slightly less healthy than reference leaf (minor differences)"
        elif difference < 30:
            comparison = "⚠️ Noticeably less healthy than reference (visible differences)"
        else:
            comparison = "❌ Significantly less healthy than reference (considerable disease/damage)"
        
        return {
            'uploaded_health_score': round(uploaded_score, 1),
            'reference_health_score': round(reference_score, 1),
            'difference': round(difference, 1),
            'comparison': comparison,
            'uploaded_details': uploaded_analysis['details'],
            'reference_details': reference_analysis['details']
        }
        
    except Exception as e:
        return {'error': str(e)}

# ═══════════════════════════════════════════════════════════════════════════
# SAMPLE HEALTHY TOMATO LEAF PROFILE (Based on research)
# ═══════════════════════════════════════════════════════════════════════════
SAMPLE_HEALTHY_CHARACTERISTICS = """
🍅 HEALTHY TOMATO LEAF PROFILE
═══════════════════════════════════════════════════════════════════════════

Visual Characteristics:
├─ Color: Vibrant dark green (not pale, not yellowish)
├─ Texture: Smooth, no visible spots or lesions
├─ Shape: Fully formed, no wilting or curling
├─ Edges: Clean, not brown or necrotic
└─ Size: Normal for plant growth stage

Color Analysis (HSV):
├─ Green Hue: 20-100° (strong green)
├─ Saturation: 30+ (vibrant, not dull)
├─ Value: 40-230 (well-lit, not dark or overexposed)
├─ Green Coverage: 40-95% of image
└─ Disease Spots: < 15% (minimal brown/yellow areas)

Health Score Requirements:
├─ Overall Health: ≥ 75%
├─ No Disease Ratio: ≥ 85%
├─ Green Coverage: ≥ 40%
├─ Color Vibrancy: ≥ 60%
└─ Uniformity: ≥ 65%

❌ SIGNS OF DISEASE (Unhealthy):
├─ Brown/black spots (bacterial or fungal)
├─ Yellow patches (nutrient deficiency or virus)
├─ White powder (powdery mildew)
├─ Holes or lesions (pest damage)
├─ Wilting or curling
├─ Pale/bleached appearance
└─ Necrotic edges (brown/black margins)
"""

if __name__ == "__main__":
    print(SAMPLE_HEALTHY_CHARACTERISTICS)
