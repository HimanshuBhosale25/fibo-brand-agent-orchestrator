import uuid
import asyncio
from datetime import datetime
from typing import Dict, Any, Optional
from enum import Enum


class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class JobManager:
    def __init__(self):
        self.jobs: Dict[str, Dict[str, Any]] = {}
    
    def create_job(self, job_type: str, params: Dict[str, Any]) -> str:
        job_id = str(uuid.uuid4())
        self.jobs[job_id] = {
            "job_id": job_id,
            "type": job_type,
            "status": JobStatus.PENDING,
            "params": params,
            "progress": None,
            "result": None,
            "error": None,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        return job_id
    
    def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        return self.jobs.get(job_id)
    
    def update_job(self, job_id: str, **updates):
        if job_id in self.jobs:
            self.jobs[job_id].update(updates)
            self.jobs[job_id]["updated_at"] = datetime.now()
    
    def set_status(self, job_id: str, status: JobStatus, progress: Optional[str] = None):
        self.update_job(job_id, status=status, progress=progress)
    
    def set_result(self, job_id: str, result: Any):
        self.update_job(job_id, status=JobStatus.COMPLETED, result=result)
    
    def set_error(self, job_id: str, error: str):
        self.update_job(job_id, status=JobStatus.FAILED, error=error)
    
    def cleanup_old_jobs(self, max_age_hours: int = 24):
        now = datetime.now()
        expired_jobs = [
            job_id for job_id, job in self.jobs.items()
            if (now - job["created_at"]).total_seconds() > max_age_hours * 3600
        ]
        for job_id in expired_jobs:
            del self.jobs[job_id]


job_manager = JobManager()
