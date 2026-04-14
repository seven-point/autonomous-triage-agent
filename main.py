import os
import shutil
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from worker import process_triage_ticket
from celery.result import AsyncResult

app = FastAPI(title="Autonomous Triage API")

# Ensure the uploads directory exists
os.makedirs("uploads", exist_ok=True)

# Serve the UI and uploaded files
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.get("/")
async def serve_ui():
    return FileResponse("static/index.html")

@app.post("/api/triage")
async def submit_ticket(
    ticket_id: str = Form(...),
    customer_issue: str = Form(...),
    image_file: UploadFile = File(...)
):
    # 1. Save the uploaded file locally
    file_path = f"uploads/{ticket_id}_{image_file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(image_file.file, buffer)

    # 2. Pass the local file path to the background worker
    task = process_triage_ticket.delay(
        ticket_id, 
        customer_issue, 
        file_path
    )
    return {"status": "Processing initiated", "task_id": task.id}

@app.get("/api/triage/status/{task_id}")
async def get_status(task_id: str):
    from worker import celery_app
    task_result = AsyncResult(task_id, app=celery_app)
    
    if task_result.state == 'PENDING':
        return {"status": "Agents are thinking..."}
    elif task_result.state == 'SUCCESS':
        return {"status": "Complete", "result": task_result.result}
    else:
        return {"status": task_result.state}