from src.services.gemini_service import GeminiService
from src.utils.config import Config
from typing import List, Dict, Any
from pathlib import Path
import json
from PIL import Image
import google.generativeai as genai



class BrandDNAExtractor:
    """
    Universal Brand DNA Extractor - Works for ANY brand
    Extracts both technical parameters AND unique brand identity elements
    """
    
    def __init__(self):
        self.gemini_service = GeminiService()
        genai.configure(api_key=Config.GOOGLE_API_KEY)
        self.vision_model = genai.GenerativeModel('gemini-2.5-flash')
    
    def extract_from_images(self, image_paths: List[str]) -> Dict[str, Any]:
        """
        Analyze multiple brand images and extract comprehensive visual DNA
        
        Args:
            image_paths: List of paths to brand example images
            
        Returns:
            Dict with complete brand guidelines (technical + identity)
        """
        print("\n" + "="*70)
        print("EXTRACTING COMPREHENSIVE BRAND DNA")
        print("="*70)
        print(f"Analyzing {len(image_paths)} images for brand identity...\n")
        
        individual_analyses = []
        
        for i, img_path in enumerate(image_paths, 1):
            print(f"{i}/{len(image_paths)} Analyzing: {Path(img_path).name}")
            analysis = self._analyze_single_image(img_path)
            individual_analyses.append(analysis)
            
            # Show preview of what was detected
            colors = analysis.get('dominant_colors', [])
            if colors and len(colors) > 0:
                print(f"    Colors: {', '.join(str(c) for c in colors[:3])}")
            else:
                print(f"    Colors: (detecting...)")
            
            lighting = analysis.get('lighting_style', 'N/A')
            if lighting and lighting != 'N/A':
                print(f"    Lighting: {lighting}")
            else:
                print(f"    Lighting: (detecting...)")
            
            sig_elements = analysis.get('signature_elements', {})
            if sig_elements and isinstance(sig_elements, dict):
                detected = False
                logos = sig_elements.get('logos_symbols', [])
                patterns = sig_elements.get('patterns_textures', [])
                shapes = sig_elements.get('unique_shapes', [])
                
                if logos or patterns or shapes:
                    print(f"    Brand Elements Detected:")
                    detected = True
                    
                if logos:
                    print(f"      - Logos/Symbols: {', '.join(logos[:3])}")
                if patterns:
                    print(f"      - Patterns: {', '.join(patterns[:2])}")
                if shapes:
                    print(f"      - Shapes: {', '.join(shapes[:2])}")
        
        print("\n" + "-"*70)
        print("Aggregating brand patterns across all images...")
        print("-"*70)
        brand_dna = self._aggregate_analyses(individual_analyses)
        
        # Display extracted DNA summary
        print("\nBRAND DNA SUCCESSFULLY EXTRACTED")
        print("="*70)
        print(f"\nTECHNICAL PARAMETERS:")
        print(f"  Colors: {', '.join(str(c) for c in brand_dna.get('color_palette', [])[:5])}")
        print(f"  Lighting: {brand_dna.get('lighting', 'N/A')}")
        print(f"  Camera: {brand_dna.get('camera_angle', 'N/A')}")
        print(f"  Composition: {brand_dna.get('composition', 'N/A')}")
        print(f"  Field of View: {brand_dna.get('fov', 'N/A')}")
        
        print(f"\nBRAND IDENTITY:")
        print(f"  Style: {brand_dna.get('brand_style', 'N/A')}")
        print(f"  Mood: {brand_dna.get('brand_mood', 'N/A')}")
        personality = brand_dna.get('brand_personality', [])
        if personality:
            print(f"  Personality: {', '.join(personality)}")
        
        sig = brand_dna.get('signature_elements', {})
        if sig:
            print(f"\nSIGNATURE ELEMENTS:")
            if sig.get('logos_symbols'):
                print(f"  Logos/Symbols: {', '.join(sig['logos_symbols'])}")
            if sig.get('patterns_textures'):
                print(f"  Patterns: {', '.join(sig['patterns_textures'][:5])}")
            if sig.get('unique_shapes'):
                print(f"  Shapes: {', '.join(sig['unique_shapes'][:5])}")
            if sig.get('typography_elements'):
                print(f"  Typography: {', '.join(sig['typography_elements'])}")
        
        motifs = brand_dna.get('visual_motifs', [])
        if motifs:
            print(f"\nVISUAL MOTIFS:")
            for motif in motifs[:5]:
                print(f"  - {motif}")
        
        context = brand_dna.get('context_settings', {})
        if context:
            print(f"\nTYPICAL CONTEXTS:")
            envs = context.get('environments', [])
            if envs:
                print(f"  Environments: {', '.join(envs)}")
            props = context.get('common_props', [])
            if props:
                print(f"  Props/Objects: {', '.join(props[:3])}")
        
        score = brand_dna.get('consistency_score', 0.0)
        print(f"\nCONSISTENCY SCORE: {score:.1%}")
        print("="*70 + "\n")
        
        return brand_dna
    
    def _analyze_single_image(self, image_path: str) -> Dict[str, Any]:
        """Analyze a single image with comprehensive brand element detection"""
        
        image = Image.open(image_path)
        
        prompt = """You are a professional brand identity analyst. Analyze this image comprehensively.

Extract ALL of the following:

1. TECHNICAL PARAMETERS (for FIBO generation):
   - dominant_colors: 5-7 specific colors (names or hex codes, most prominent first)
   - lighting_style: One of: natural, studio, dramatic, soft, golden-hour, blue-hour, neon, moody
   - camera_angle: One of: eye-level, low-angle, high-angle, bird-eye-view, worm-eye-view, dutch-angle
   - fov: One of: wide, normal, telephoto, ultra-wide, macro
   - composition: One of: rule-of-thirds, centered, symmetrical, asymmetrical, leading-lines, frame-within-frame
   - mood: Specific emotional tone (e.g., energetic, luxurious, minimal, playful, aggressive, elegant)

2. SIGNATURE ELEMENTS (unique brand identifiers):
   {
     "logos_symbols": ["specific logos, icons, swooshes, checkmarks, animals, mascots"],
     "patterns_textures": ["stripes, dots, grid, weave, embossed, glossy, matte, metallic"],
     "unique_shapes": ["distinctive geometric forms, curves, angles"],
     "typography_elements": ["font style if text visible: bold, italic, serif, sans-serif, script"],
     "color_treatments": ["gradients, monochrome, duotone, vibrant, muted, neon"]
   }

3. VISUAL MOTIFS (recurring visual themes):
   - List of visual themes: ["motion blur", "geometric patterns", "organic shapes", "urban", "nature", "technology", "vintage", "futuristic", "minimalist", "maximalist"]

4. PRODUCT PRESENTATION (how products are shown):
   {
     "product_placement": "how product is positioned (floating, on-surface, in-hand, worn, action-shot)",
     "background_style": "background type (solid-color, gradient, environment, texture, abstract)",
     "focus_technique": "shallow-depth-of-field, full-focus, bokeh, vignette"
   }

5. CONTEXT & ENVIRONMENT:
   {
     "typical_settings": ["studio", "outdoor", "urban", "nature", "lifestyle", "sport", "luxury"],
     "common_props": ["specific objects that appear: e.g., concrete, wood, marble, fabric, grass"],
     "human_presence": "none, hands-only, full-body, face-visible, silhouette, crowd"
   }

6. BRAND PERSONALITY (visual character):
   - brand_attributes: 3-5 adjectives (e.g., "athletic", "premium", "rebellious", "innovative", "timeless", "bold", "sophisticated")

7. STYLE INDICATORS:
   {
     "aesthetic": "overall aesthetic (e.g., sporty, luxury, streetwear, minimalist, tech, vintage)",
     "editing_style": "high-contrast, soft-tones, saturated, desaturated, film-grain, clean",
     "finish_quality": "professional, editorial, casual, artistic, commercial"
   }

Return ONLY valid JSON with ALL these fields. Be SPECIFIC - don't be generic. If you see a swoosh, say "swoosh". If you see stripes, say "three parallel stripes". If product is on concrete, say "concrete surface"."""
        
        try:
            response = self.vision_model.generate_content([prompt, image])
            response_text = response.text.strip()
            
            # Clean markdown if present
            if response_text.startswith("```"):
                lines = response_text.split('\n')
                response_text = '\n'.join(lines[1:-1])
                if response_text.startswith('json'):
                    response_text = response_text[4:].strip()
            
            parsed = json.loads(response_text)
            return parsed
            
        except json.JSONDecodeError as e:
            print(f"    Warning - JSON parsing failed: {e}")
            return self._get_default_analysis()
        except Exception as e:
            print(f"    Warning - Analysis failed: {e}")
            return self._get_default_analysis()
    
    def _get_default_analysis(self) -> Dict[str, Any]:
        """Return comprehensive default analysis when vision fails"""
        return {
            "dominant_colors": ["gray", "white", "black"],
            "lighting_style": "natural",
            "camera_angle": "eye-level",
            "fov": "normal",
            "composition": "centered",
            "mood": "neutral",
            "signature_elements": {
                "logos_symbols": [],
                "patterns_textures": [],
                "unique_shapes": [],
                "typography_elements": [],
                "color_treatments": []
            },
            "visual_motifs": [],
            "product_presentation": {
                "product_placement": "on-surface",
                "background_style": "solid-color",
                "focus_technique": "full-focus"
            },
            "context_environment": {
                "typical_settings": ["studio"],
                "common_props": [],
                "human_presence": "none"
            },
            "brand_attributes": ["clean", "minimal"],
            "style_indicators": {
                "aesthetic": "minimal",
                "editing_style": "clean",
                "finish_quality": "professional"
            }
        }
    
    def _aggregate_analyses(self, analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate comprehensive brand DNA from all images"""
        
        schema_description = """
        {
            "color_palette": ["5-7 most frequently appearing colors across all images"],
            "lighting": "most common lighting style",
            "camera_angle": "most common camera angle",
            "fov": "most common field of view",
            "composition": "most common composition style",
            "brand_mood": "overall emotional tone that best represents the brand",
            "brand_style": "concise overall style (2-4 words)",
            
            "signature_elements": {
                "logos_symbols": ["ALL unique logos, symbols, icons found"],
                "patterns_textures": ["ALL patterns and textures identified"],
                "unique_shapes": ["distinctive geometric forms"],
                "typography_elements": ["font/text styles"],
                "color_treatments": ["special color techniques"]
            },
            
            "visual_motifs": ["list of ALL recurring visual themes across images"],
            
            "product_presentation": {
                "typical_placement": "most common product positioning",
                "typical_background": "most common background style",
                "typical_focus": "most common focus technique"
            },
            
            "context_settings": {
                "environments": ["typical settings where brand appears"],
                "common_props": ["objects frequently present"],
                "human_element": "typical human presence pattern"
            },
            
            "brand_personality": ["3-5 adjectives that capture brand character"],
            
            "aesthetic_profile": {
                "primary_aesthetic": "dominant aesthetic style",
                "editing_approach": "consistent editing style",
                "quality_level": "finish quality"
            },
            
            "consistency_score": 0.0-1.0,
            
            "brand_prompt_template": "A single sentence capturing the complete brand visual style for use in prompts"
        }
        """
        
        prompt = f"""You are aggregating brand DNA from {len(analyses)} images.

CRITICAL INSTRUCTIONS:
1. Identify ALL unique signature elements - these define the brand
2. Find patterns that appear in multiple images
3. Combine ALL unique elements, don't drop anything important
4. The more specific you are, the better (e.g., "swoosh logo" not just "logo")
5. Create a brand_prompt_template that captures the complete visual DNA

IMAGE ANALYSES:
{json.dumps(analyses, indent=2)}

Return comprehensive brand DNA that combines ALL unique findings."""
        
        result = self.gemini_service.generate_json(prompt, schema_description)
        return result
    
    def save_brand_profile(self, brand_dna: Dict[str, Any], brand_name: str) -> str:
        """Save comprehensive brand DNA profile"""
        profile_dir = Path("outputs/brand_profiles")
        profile_dir.mkdir(parents=True, exist_ok=True)
        
        profile_path = profile_dir / f"{brand_name.lower().replace(' ', '_')}_profile.json"
        
        # Add metadata
        from datetime import datetime
        brand_dna['_metadata'] = {
            'brand_name': brand_name,
            'created_at': datetime.now().isoformat(),
            'version': '2.0_comprehensive'
        }
        
        with open(profile_path, 'w') as f:
            json.dump(brand_dna, f, indent=2)
        
        print(f"Comprehensive brand profile saved: {profile_path}")
        return str(profile_path)
    
    def load_brand_profile(self, brand_name: str) -> Dict[str, Any]:
        """Load brand profile"""
        profile_dir = Path("outputs/brand_profiles")
        profile_path = profile_dir / f"{brand_name.lower().replace(' ', '_')}_profile.json"
        
        if not profile_path.exists():
            raise FileNotFoundError(f"Brand profile not found: {profile_path}")
        
        with open(profile_path, 'r') as f:
            return json.load(f)
