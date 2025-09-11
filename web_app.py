import asyncio
import json
import os
import tempfile
from pathlib import Path
from typing import List, Optional, Dict, Any
import uvicorn
from fastapi import FastAPI, File, Form, UploadFile, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import sys
from fastapi.middleware.cors import CORSMiddleware

# Add the project root to Python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from src.backend.agents.agent_manager import SimpleInternshipOrchestrator

app = FastAPI(title="Agent Manager Web Interface")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for local dev, restrict in prod
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create directories for static files and templates
static_dir = Path("static")
templates_dir = Path("templates")
static_dir.mkdir(exist_ok=True)
templates_dir.mkdir(exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")

# Global variables to store uploaded file path and agent results
uploaded_cv_path: Optional[Path] = None
stored_results: Dict[str, Any] = {}

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Serve the main page"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/applications", response_class=HTMLResponse)
async def applications_page(request: Request):
    """Serve the applications page for future content"""
    return templates.TemplateResponse("applications.html", {"request": request})

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Handle file upload"""
    global uploaded_cv_path
    
    try:
        print(f"Upload request received for file: {file.filename}")
        
        if not file.filename.endswith('.pdf'):
            return JSONResponse(
                status_code=400,
                content={"error": "Only PDF files are allowed"}
            )
        
        # Save uploaded file to temporary location
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            uploaded_cv_path = Path(tmp_file.name)
        
        print(f"File saved to: {uploaded_cv_path}")
        
        return JSONResponse(
            content={
                "message": "File uploaded successfully",
                "filename": file.filename,
                "size": len(content)
            }
        )
    except Exception as e:
        print(f"Upload error: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"error": f"Upload failed: {str(e)}"}
        )

@app.post("/start")
async def start_agents(
    job_urls: str = Form(...)
):
    """Start the agent manager with uploaded CV and provided parameters"""
    global uploaded_cv_path
    
    if not uploaded_cv_path or not uploaded_cv_path.exists():
        return JSONResponse(
            status_code=400,
            content={"error": "No CV file uploaded or file not found"}
        )
    
    try:
        # Parse job URLs from JSON string
        job_url_list = json.loads(job_urls)
        if not job_url_list:
            return JSONResponse(
                status_code=400,
                content={"error": "At least one job URL is required"}
            )
        
        # Hardcode the company name
        company_list = ["Aquatic Capital Management"]
        
        # Initialize the orchestrator
        orchestrator = SimpleInternshipOrchestrator(uploaded_cv_path)
        
        # For now, use the first URL (can be extended to handle multiple URLs)
        job_url = job_url_list[0]
        
        # Run the agents
        results = await orchestrator.run_all(
            job_url=job_url,
            companies=company_list
        )
        
        # Store results globally for the applications page
        global stored_results
        stored_results = {
            "job_url": job_url,
            "company": company_list[0],
            "results": results,
            "timestamp": asyncio.get_event_loop().time()
        }
        
        return JSONResponse(
            content={
                "message": "Agents completed successfully",
                "job_url": job_url,
                "company": company_list[0],
                "results": results
            }
        )
        
    except json.JSONDecodeError:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid job URLs format"}
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error running agents: {str(e)}"}
        )

@app.get("/status")
async def get_status():
    """Get current status of uploaded file"""
    global uploaded_cv_path
    
    if uploaded_cv_path and uploaded_cv_path.exists():
        return JSONResponse(
            content={
                "file_uploaded": True,
                "filename": uploaded_cv_path.name,
                "size": uploaded_cv_path.stat().st_size
            }
        )
    else:
        return JSONResponse(
            content={"file_uploaded": False}
        )

@app.get("/results")
async def get_results():
    """Get stored agent results"""
    global stored_results
    
    if stored_results:
        return JSONResponse(content=stored_results)
    else:
        return JSONResponse(
            status_code=404,
            content={"error": "No results available"}
        )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
