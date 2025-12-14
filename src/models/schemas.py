from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class GenerationRequest(BaseModel):
    """User's initial request for image generation"""
    prompt: str = Field(..., description="Natural language description of what to generate")
    brand_guidelines: Optional[Dict[str, Any]] = Field(None, description="Optional brand guidelines")
    num_variants: int = Field(1, description="Number of variants to generate", ge=1, le=20)


class AnalyzedRequirements(BaseModel):
    """Output from Agent 1: Requirements Analyzer"""
    subject: str
    style: str
    mood: str
    technical_specs: Dict[str, Any]
    raw_prompt: str


class FIBOJsonParams(BaseModel):
    """Structured JSON parameters for FIBO"""
    prompt: str
    negative_prompt: Optional[str] = ""
    num_inference_steps: int = Field(30, ge=20, le=50)
    guidance_scale: float = Field(3.5, ge=1.0, le=10.0)
    seed: Optional[int] = None
    # FIBO-specific parameters
    camera_angle: Optional[str] = None
    fov: Optional[str] = None
    color_palette: Optional[List[str]] = None
    lighting: Optional[str] = None
    composition: Optional[str] = None


class ValidationResult(BaseModel):
    """Output from Agent 3: Brand Validator"""
    is_valid: bool
    issues: List[str] = []
    suggestions: List[str] = []
    validated_params: Optional[FIBOJsonParams] = None


class GenerationResult(BaseModel):
    """Final output with image and metadata"""
    image_url: str
    json_params: FIBOJsonParams
    timestamp: datetime
    validation_result: ValidationResult
    generation_id: str
