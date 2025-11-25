from __future__ import annotations

import logging
import asyncio
import uuid
from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl

from .core.config import settings
from .core.http_client import fetch_all
from .core.logging_utils import configure_logging


# Ensure logging is configured when running via uvicorn
configure_logging(settings.log_level)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Async Playground API",
    version="0.1.0",
    description="A tiny API to demo async HTTP concurrency.",
)


class JobStatus(str):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Job(BaseModel):
    id: str
    status: str
    result: Optional[List[str]] = None
    error: Optional[str] = None


# In-memory job store (OK for learning / single-process dev)
jobs: Dict[str, Job] = {}


class FetchRequest(BaseModel):
    urls: List[HttpUrl]
    timeout: Optional[float] = None
    max_concurrent: Optional[int] = None
    global_timeout: Optional[float] = None


class FetchResponse(BaseModel):
    results: List[str]


class JobCreateRequest(BaseModel):
    urls: List[HttpUrl]
    timeout: Optional[float] = None
    max_concurrent: Optional[int] = None
    global_timeout: Optional[float] = None


class JobStatusResponse(BaseModel):
    id: str
    status: str
    result: Optional[List[str]] = None
    error: Optional[str] = None


async def _run_job(
    job_id: str,
    urls: List[str],
    timeout: float,
    max_concurrent: int,
    global_timeout: Optional[float],
) -> None:
    """Background task that runs a fetch_all job and updates the job store."""
    job = jobs[job_id]
    job.status = JobStatus.RUNNING
    jobs[job_id] = job

    try:
        results = await fetch_all(
            urls=urls,
            timeout=timeout,
            max_concurrent=max_concurrent,
            global_timeout=global_timeout,
        )
    except asyncio.TimeoutError:
        logger.warning("Job %s hit global timeout", job_id)
        job.status = JobStatus.FAILED
        job.error = "Global timeout while fetching URLs"
    except asyncio.CancelledError:
        logger.info("Job %s was cancelled", job_id)
        job.status = JobStatus.FAILED
        job.error = "Job was cancelled"
        raise
    except Exception as exc:  # catch-all for demo purposes
        logger.exception("Job %s failed with error", job_id)
        job.status = JobStatus.FAILED
        job.error = str(exc)
    else:
        job.status = JobStatus.COMPLETED
        job.result = results

    jobs[job_id] = job


@app.post("/fetch", response_model=FetchResponse)
async def fetch(request: FetchRequest) -> FetchResponse:
    timeout = request.timeout or settings.http_timeout
    max_concurrent = request.max_concurrent or settings.http_max_concurrent
    global_timeout = request.global_timeout

    if max_concurrent <= 0:
        raise HTTPException(status_code=400, detail="max_concurrent must be > 0")
    if timeout <= 0:
        raise HTTPException(status_code=400, detail="timeout must be > 0")

    try:
        results = await fetch_all(
            urls=[str(u) for u in request.urls],
            timeout=timeout,
            max_concurrent=max_concurrent,
            global_timeout=global_timeout,
        )
    except asyncio.TimeoutError:
        # Our own global timeout
        logger.warning("Global timeout in /fetch endpoint")
        raise HTTPException(
            status_code=504, detail="Global timeout while fetching URLs"
        )
    except asyncio.CancelledError:
        # Client disconnected or server is shutting down
        logger.info("Request to /fetch was cancelled (client disconnected?)")
        raise
    return FetchResponse(results=results)


@app.post("/jobs", response_model=JobStatusResponse)
async def create_job(request: JobCreateRequest) -> JobStatusResponse:
    timeout = request.timeout or settings.http_timeout
    max_concurrent = request.max_concurrent or settings.http_max_concurrent
    global_timeout = request.global_timeout

    if max_concurrent <= 0:
        raise HTTPException(status_code=400, detail="max_concurrent must be > 0")
    if timeout <= 0:
        raise HTTPException(status_code=400, detail="timeout must be > 0")

    job_id = str(uuid.uuid4())
    job = Job(id=job_id, status=JobStatus.PENDING, result=None, error=None)
    jobs[job_id] = job

    urls = [str(u) for u in request.urls]

    logger.info("Starting job %s for %d URLs", job_id, len(urls))

    # Fire-and-forget background task
    asyncio.create_task(
        _run_job(
            job_id=job_id,
            urls=urls,
            timeout=timeout,
            max_concurrent=max_concurrent,
            global_timeout=global_timeout,
        )
    )

    return JobStatusResponse(id=job_id, status=job.status)


@app.get("/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job(job_id: str) -> JobStatusResponse:
    job = jobs.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    return JobStatusResponse(
        id=job.id,
        status=job.status,
        result=job.result,
        error=job.error,
    )
