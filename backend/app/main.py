from fastapi import FastAPI, Depends, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
import json

from . import models, scraper
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Google Maps Menu Scraper")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ScrapeRequest(BaseModel):
    restaurant_name: str

class ScrapeResponse(BaseModel):
    id: int
    restaurant_name: str
    status: str
    data: str | None = None

    class Config:
        from_attributes = True

def run_scrape_task(job_id: int, restaurant_name: str, db: Session):
    try:
        result = scraper.scrape_google_maps_menu(restaurant_name)
        job = db.query(models.ScrapeJob).filter(models.ScrapeJob.id == job_id).first()
        if job:
            if result.get("status") == "success":
                job.status = "completed"
                job.data = json.dumps(result)
            else:
                job.status = "failed"
                job.data = json.dumps({"error": result.get("error")})
            db.commit()
    except Exception as e:
        job = db.query(models.ScrapeJob).filter(models.ScrapeJob.id == job_id).first()
        if job:
            job.status = "failed"
            job.data = json.dumps({"error": str(e)})
            db.commit()

@app.post("/api/scrape", response_model=ScrapeResponse)
def create_scrape_job(request: ScrapeRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    job = models.ScrapeJob(restaurant_name=request.restaurant_name, status="pending")
    db.add(job)
    db.commit()
    db.refresh(job)
    
    background_tasks.add_task(run_scrape_task, job.id, request.restaurant_name, db)
    
    return job

@app.get("/api/jobs", response_model=List[ScrapeResponse])
def list_jobs(db: Session = Depends(get_db), limit: int = 10):
    jobs = db.query(models.ScrapeJob).order_by(models.ScrapeJob.id.desc()).limit(limit).all()
    return jobs

@app.get("/api/jobs/{job_id}", response_model=ScrapeResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(models.ScrapeJob).filter(models.ScrapeJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
