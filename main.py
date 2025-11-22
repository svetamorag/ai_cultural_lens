from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from models import JobResult, JobStatus, ImageAnalysis, TranslationResult, GenerationResult
from services import vision_service, translation_service, generation_service, storage_service
from config import config
import uuid
import os
import traceback

app = FastAPI(title="Cultural Image Localization API")

# In-memory job store for MVP (Use Redis/DB for production)
jobs = {}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/localize", response_model=JobResult)
async def localize_image(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    target_culture: str = Form(...)
):
    # Validate file
    if file.content_type not in ["image/jpeg", "image/png"]:
        raise HTTPException(status_code=400, detail="Invalid file type. Only JPEG and PNG are supported.")
    
    # Create Job ID
    job_id = str(uuid.uuid4())
    jobs[job_id] = JobResult(job_id=job_id, status=JobStatus.PENDING)
    
    # Save file
    try:
        file_path = storage_service.save_upload_file(file)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    # Start processing in background
    background_tasks.add_task(process_localization_pipeline, job_id, file_path, target_culture)
    
    return jobs[job_id]

@app.get("/jobs/{job_id}", response_model=JobResult)
async def get_job_status(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs[job_id]

async def process_localization_pipeline(job_id: str, image_path: str, target_culture: str):
    job = jobs[job_id]
    job.status = JobStatus.PROCESSING
    
    try:
        # Step 1: Analyze Image
        print(f"[{job_id}] Starting analysis...")
        analysis = vision_service.analyze_image(image_path)
        job.analysis = analysis
        
        # Step 2: Cultural Translation
        print(f"[{job_id}] Starting translation for {target_culture}...")
        translation = translation_service.adapt_culture(analysis, target_culture)
        job.translation = translation
        
        # Step 3: Generate Localized Image
        print(f"[{job_id}] Starting generation...")
        generation = generation_service.generate_localized_image(analysis, translation, target_culture)
        job.generation = generation
        
        job.status = JobStatus.COMPLETED
        print(f"[{job_id}] Completed successfully.")
        
    except Exception as e:
        print(f"[{job_id}] Failed: {e}")
        traceback.print_exc()
        job.status = JobStatus.FAILED
        job.error_message = str(e)
