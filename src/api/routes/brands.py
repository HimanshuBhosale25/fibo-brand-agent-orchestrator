from fastapi import APIRouter, BackgroundTasks, UploadFile, File, Form, HTTPException
from typing import List
from pathlib import Path
from datetime import datetime
import shutil

from src.api.models.api_models import (
    BrandExtractionRequest, 
    JobResponse, 
    BrandProfile,
    BrandListResponse
)
from src.api.services.job_manager import job_manager, JobStatus
from src.agents.brand_dna_extractor import BrandDNAExtractor
import traceback


router = APIRouter()


async def run_brand_extraction_task(job_id: str, brand_name: str, image_paths: List[str]):
    try:
        job_manager.set_status(job_id, JobStatus.PROCESSING, "Initializing Brand DNA extractor")
        
        extractor = BrandDNAExtractor()
        
        job_manager.set_status(job_id, JobStatus.PROCESSING, f"Analyzing {len(image_paths)} images")
        
        brand_dna = extractor.extract_from_images(image_paths)
        profile_path = extractor.save_brand_profile(brand_dna, brand_name)
        
        result = {
            "brand_name": brand_name,
            "profile_path": profile_path,
            "brand_dna": brand_dna,
            "created_at": datetime.now().isoformat()
        }
        
        job_manager.set_result(job_id, result)
        
    except Exception as e:
        error_msg = f"Brand extraction failed: {str(e)}\n{traceback.format_exc()}"
        job_manager.set_error(job_id, error_msg)


@router.post("/brands/extract", response_model=JobResponse)
async def extract_brand_dna(
    background_tasks: BackgroundTasks,
    brand_name: str = Form(...),
    images: List[UploadFile] = File(...)
):
    """
    Extract brand DNA from uploaded images
    """
    if len(images) < 2 or len(images) > 5:
        raise HTTPException(status_code=400, detail="Please upload 2-5 images")
    
    upload_dir = Path("outputs/temp_uploads")
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    image_paths = []
    for image in images:
        file_path = upload_dir / f"{brand_name}_{image.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        image_paths.append(str(file_path))
    
    job_id = job_manager.create_job("brand_extraction", {
        "brand_name": brand_name,
        "image_paths": image_paths
    })
    
    background_tasks.add_task(run_brand_extraction_task, job_id, brand_name, image_paths)
    
    return JobResponse(
        job_id=job_id,
        status="pending",
        message=f"Brand DNA extraction started for '{brand_name}'",
        created_at=datetime.now()
    )


@router.get("/brands", response_model=BrandListResponse)
async def list_brands():
    """
    List all saved brand profiles
    """
    profiles_dir = Path("outputs/brand_profiles")
    profiles_dir.mkdir(parents=True, exist_ok=True)
    
    brand_files = list(profiles_dir.glob("*_profile.json"))
    brands = [f.stem.replace("_profile", "") for f in brand_files]
    
    return BrandListResponse(
        brands=brands,
        total=len(brands)
    )


@router.get("/brands/{brand_name}", response_model=BrandProfile)
async def get_brand_profile(brand_name: str):
    """
    Get specific brand profile details
    """
    extractor = BrandDNAExtractor()
    
    try:
        brand_dna = extractor.load_brand_profile(brand_name)
        profile_path = Path("outputs/brand_profiles") / f"{brand_name.lower().replace(' ', '_')}_profile.json"
        
        return BrandProfile(
            brand_name=brand_name,
            profile_path=str(profile_path),
            brand_dna=brand_dna,
            created_at=datetime.fromtimestamp(profile_path.stat().st_mtime)
        )
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Brand profile '{brand_name}' not found")
