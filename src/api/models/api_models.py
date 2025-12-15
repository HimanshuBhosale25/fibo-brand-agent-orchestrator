from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class GenerateRequest(BaseModel):
    prompt: str = Field(..., description="Image generation prompt")
    brand_name: Optional[str] = Field(None, description="Brand profile to use")
    num_variants: int = Field(1, ge=1, le=5, description="Number of variants")


class BrandExtractionRequest(BaseModel):
    brand_name: str = Field(..., description="Name for brand profile")
    image_urls: List[str] = Field(..., min_items=2, max_items=5, description="URLs or paths to brand images")


class JobResponse(BaseModel):
    job_id: str
    status: str
    message: str
    created_at: datetime


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    progress: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class GenerationResult(BaseModel):
    success: bool
    job_id: str
    image_path: Optional[str] = None
    image_path_16bit: Optional[str] = None
    params_path: Optional[str] = None
    metrics: Optional[Dict[str, Any]] = None
    iterations: int = 0
    messages: List[str] = []
    errors: List[str] = []


class BrandProfile(BaseModel):
    brand_name: str
    profile_path: str
    brand_dna: Dict[str, Any]
    created_at: datetime


class BrandListResponse(BaseModel):
    brands: List[str]
    total: int
