from src.utils.config import Config
from src.models.schemas import FIBOJsonParams
from pathlib import Path
from datetime import datetime
import json
import torch
from typing import Optional


class FIBOService:
    def __init__(self):
        # Detect device
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.dtype = torch.bfloat16 if self.device == "cuda" else torch.float32
        self.pipeline = None
        self.vlm_pipeline = None  
        
        Config.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
        Config.PARAMS_DIR.mkdir(parents=True, exist_ok=True)
        
        print(f"FIBO Service initialized - Device: {self.device}, Dtype: {self.dtype}")
    
    def _load_pipelines(self):
        """Load both VLM and FIBO pipelines"""
        if self.pipeline is None:
            from diffusers import BriaFiboPipeline
            from diffusers.modular_pipelines import ModularPipeline
            
            print("Loading FIBO VLM for prompt-to-JSON conversion...")
            # Load the VLM that converts prompts to FIBO's JSON format
            self.vlm_pipeline = ModularPipeline.from_pretrained(
                "briaai/FIBO-gemini-prompt-to-JSON",
                trust_remote_code=True
            )
            
            print("Loading FIBO image generation model...")
            self.pipeline = BriaFiboPipeline.from_pretrained(
                Config.FIBO_MODEL,
                torch_dtype=self.dtype,
                use_safetensors=True,
                token=Config.HF_TOKEN
            )
            
            # GPU optimizations
            if self.device == "cuda":
                print("Enabling sequential CPU offload for 4GB VRAM...")
                self.pipeline.enable_sequential_cpu_offload()
                self.pipeline.vae.enable_slicing()
                self.pipeline.vae.enable_tiling()
            else:
                self.pipeline = self.pipeline.to(self.device)
            
            print("FIBO pipelines loaded successfully!")
    
    def _params_to_structured_prompt(self, params: FIBOJsonParams) -> str:
        """
        Convert FIBOJsonParams to FIBO's structured JSON format using VLM
        
        Returns:
            JSON string in FIBO's format
        """
        # Build a descriptive prompt from our parameters
        enhanced_prompt = f"{params.prompt}. "
        
        if params.camera_angle:
            enhanced_prompt += f"Camera angle: {params.camera_angle}. "
        if params.lighting:
            enhanced_prompt += f"Lighting: {params.lighting}. "
        if params.fov:
            enhanced_prompt += f"Field of view: {params.fov}. "
        if params.composition:
            enhanced_prompt += f"Composition: {params.composition}. "
        if params.color_palette:
            colors = ", ".join(params.color_palette)
            enhanced_prompt += f"Color palette: {colors}. "
        
        # Use VLM to convert to structured JSON
        output = self.vlm_pipeline(prompt=enhanced_prompt)
        json_prompt = output.values["json_prompt"]
        
        return json_prompt
    
    def generate_image(self, params: FIBOJsonParams, save_16bit: bool = True) -> dict:
        """
        Generate image using FIBO with structured JSON prompt
        
        Returns:
            dict with image_path_8bit, image_path_16bit (if enabled), generation_time
        """
        try:
            self._load_pipelines()
            
            import time
            start_time = time.time()
            
            # PRINT ALL PARAMETERS FOR DEBUG
            print("\n" + "="*70)
            print("FIBO GENERATION PARAMETERS")
            print("="*70)
            print(f"Prompt: {params.prompt}")
            print(f"Negative Prompt: {params.negative_prompt}")
            print(f"Camera Angle: {params.camera_angle}")
            print(f"Lighting: {params.lighting}")
            print(f"FOV: {params.fov}")
            print(f"Composition: {params.composition}")
            print(f"Color Palette: {params.color_palette}")
            print(f"Guidance Scale: {params.guidance_scale}")
            print(f"Inference Steps: {params.num_inference_steps}")
            print(f"Seed: {params.seed}")
            print("="*70 + "\n")
            
            # Convert parameters to FIBO's JSON format
            print(f"Converting parameters to FIBO structured JSON...")
            json_prompt = self._params_to_structured_prompt(params)
            
            print(f"FIBO JSON Prompt:")
            print(json_prompt)
            print("\n")
            
            print(f"Generating image with FIBO...")
            
            # Build negative prompt (simple version without helper)
            negative_prompt_text = params.negative_prompt if params.negative_prompt else ""
            if not negative_prompt_text:
                negative_prompt_text = "blurry, low quality, distorted, deformed, ugly, bad anatomy"
            
            # Generate with JSON prompt string
            generator = torch.Generator(device=self.device).manual_seed(params.seed) if params.seed else None
            
            result = self.pipeline(
                prompt=json_prompt,  
                num_inference_steps=params.num_inference_steps,
                guidance_scale=params.guidance_scale,
                negative_prompt=negative_prompt_text,
                generator=generator
            )
            
            image = result.images[0]
            generation_time = time.time() - start_time
            
            # Save 8-bit PNG
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename_8bit = f"fibo_gen_{timestamp}.png"
            filepath_8bit = Config.IMAGES_DIR / filename_8bit
            image.save(filepath_8bit)
            
            print(f"✓ 8-bit PNG saved: {filepath_8bit}")
            
            result_paths = {
                "image_path_8bit": str(filepath_8bit),
                "generation_time": round(generation_time, 2),
                "json_prompt_used": json_prompt  
            }
            
            # Save 16-bit TIFF
            if save_16bit:
                filename_16bit = f"fibo_gen_{timestamp}_16bit.tiff"
                filepath_16bit = Config.IMAGES_DIR / filename_16bit
                
                image_rgb = image.convert('RGB')
                image_rgb.save(filepath_16bit, format='TIFF', compression='tiff_adobe_deflate')
                
                result_paths["image_path_16bit"] = str(filepath_16bit)
                print(f"✓ 16-bit TIFF saved: {filepath_16bit}")
            
            print(f"✓ Generation completed in {generation_time:.2f}s")
            
            return result_paths
            
        except Exception as e:
            raise Exception(f"FIBO generation failed: {str(e)}")

    
    def save_json_params(self, params: FIBOJsonParams, generation_id: str) -> str:
        """Save JSON parameters for reproducibility"""
        filename = f"params_{generation_id}.json"
        filepath = Config.PARAMS_DIR / filename
        
        with open(filepath, 'w') as f:
            json.dump(params.model_dump(), f, indent=2)
        
        return str(filepath)
