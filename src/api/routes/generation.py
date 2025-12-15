from fastapi import APIRouter, BackgroundTasks, HTTPException
from src.api.models.api_models import GenerateRequest, JobResponse, GenerationResult
from src.api.services.job_manager import job_manager, JobStatus
from src.main import BrandAgentOrchestrator
from src.models.schemas import GenerationRequest as CoreGenerationRequest
from datetime import datetime
import traceback


router = APIRouter()


async def run_generation_task(job_id: str, request: GenerateRequest):
    try:
        job_manager.set_status(job_id, JobStatus.PROCESSING, "Initializing orchestrator")
        
        orchestrator = BrandAgentOrchestrator()
        
        job_manager.set_status(job_id, JobStatus.PROCESSING, "Starting multi-agent workflow")
        
        if request.brand_name:
            result = orchestrator.generate_with_brand_dna(
                prompt=request.prompt,
                brand_name=request.brand_name
            )
        else:
            core_request = CoreGenerationRequest(
                prompt=request.prompt,
                num_variants=request.num_variants
            )
            result = orchestrator.generate(core_request)
        
        job_manager.set_result(job_id, result)
        
    except Exception as e:
        error_msg = f"Generation failed: {str(e)}\n{traceback.format_exc()}"
        job_manager.set_error(job_id, error_msg)


@router.post("/generate", response_model=JobResponse)
async def generate_image(request: GenerateRequest, background_tasks: BackgroundTasks):
    """
    Generate image using multi-agent workflow
    Returns job_id for async status checking
    """
    job_id = job_manager.create_job("generation", request.dict())
    
    background_tasks.add_task(run_generation_task, job_id, request)
    
    return JobResponse(
        job_id=job_id,
        status="pending",
        message="Generation started. Check /api/status/{job_id} for progress.",
        created_at=datetime.now()
    )


@router.post("/generate/sync", response_model=GenerationResult)
async def generate_image_sync(request: GenerateRequest):
    """
    Generate image synchronously (blocking, for testing)
    """
    try:
        orchestrator = BrandAgentOrchestrator()
        
        if request.brand_name:
            result = orchestrator.generate_with_brand_dna(
                prompt=request.prompt,
                brand_name=request.brand_name
            )
        else:
            core_request = CoreGenerationRequest(
                prompt=request.prompt,
                num_variants=request.num_variants
            )
            result = orchestrator.generate(core_request)
        
        return GenerationResult(
            success=result["success"],
            job_id="sync",
            image_path=result.get("image_path"),
            image_path_16bit=result.get("image_path_16bit"),
            params_path=result.get("params_path"),
            metrics=result.get("metrics"),
            iterations=result.get("iterations", 0),
            messages=result.get("messages", []),
            errors=result.get("errors", [])
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
