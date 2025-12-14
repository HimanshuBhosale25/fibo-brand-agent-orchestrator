from src.utils.config import Config
from src.models.schemas import FIBOJsonParams
from pathlib import Path
from datetime import datetime
import json
import torch

class FIBOService:
    def __init__(self):
        self.device = "cpu"  # Using CPU since no GPU
        self.pipeline = None
        
        Config.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
        Config.PARAMS_DIR.mkdir(parents=True, exist_ok=True)
    
    def _load_pipeline(self):
        """Lazy load the FIBO pipeline"""
        if self.pipeline is None:
            from diffusers import DiffusionPipeline
            
            print("Loading FIBO model (this may take a few minutes on first run)...")
            self.pipeline = DiffusionPipeline.from_pretrained(
                Config.FIBO_MODEL,
                torch_dtype=torch.float32,  # Use float32 for CPU
                use_safetensors=True,
                token=Config.HF_TOKEN
            )
            self.pipeline = self.pipeline.to(self.device)
            print("FIBO model loaded successfully!")
    
    def generate_image(self, params: FIBOJsonParams) -> str:
        """
        Generate image using FIBO locally
        """
        try:
            self._load_pipeline()
            
            print(f"Generating image with FIBO (this will take several minutes on CPU)...")
            
            # Generate image
            result = self.pipeline(
                prompt=params.prompt,
                negative_prompt=params.negative_prompt or "",
                num_inference_steps=params.num_inference_steps,
                guidance_scale=params.guidance_scale,
                generator=torch.Generator(device=self.device).manual_seed(params.seed) if params.seed else None
            )
            
            image = result.images[0]
            
            # Save image
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"fibo_gen_{timestamp}.png"
            filepath = Config.IMAGES_DIR / filename
            
            image.save(filepath)
            print(f"Image saved to: {filepath}")
            
            return str(filepath)
            
        except Exception as e:
            raise Exception(f"FIBO generation failed: {str(e)}")
    
    def save_json_params(self, params: FIBOJsonParams, generation_id: str) -> str:
        """
        Save JSON parameters for reproducibility
        """
        filename = f"params_{generation_id}.json"
        filepath = Config.PARAMS_DIR / filename
        
        with open(filepath, 'w') as f:
            json.dump(params.model_dump(), f, indent=2)
        
        return str(filepath)
