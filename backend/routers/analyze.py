import uuid
from fastapi import APIRouter, BackgroundTasks, HTTPException
from models import AnalyzeRequest
from state import tasks_store
from services.agent import run_trading_agents

router = APIRouter()

@router.post("/analyze")
async def analyze_stock(req: AnalyzeRequest, background_tasks: BackgroundTasks):
    task_id = str(uuid.uuid4())
    background_tasks.add_task(
        run_trading_agents, 
        task_id, 
        req.ticker, 
        req.date, 
        req.selected_analysts, 
        req.research_depth, 
        req.llm_provider, 
        req.llm_model
    )
    return {"task_id": task_id, "status": "running"}

@router.get("/status/{task_id}")
async def get_status(task_id: str):
    if task_id not in tasks_store:
        return {"status": "not_found"}
        
    task_info = tasks_store[task_id]
    
    # Safely get logs from buffer
    logs = task_info.get("logs", "")
    if task_info.get("log_buffer"):
        try:
            logs = task_info["log_buffer"].getvalue()
        except Exception:
            pass
            
    return {
        "status": task_info["status"],
        "result": task_info.get("result"),
        "error": task_info.get("error"),
        "logs": logs,
        "state": task_info.get("state"),
        "stats": task_info.get("stats")
    }

@router.post("/cancel/{task_id}")
async def cancel_analysis(task_id: str):
    if task_id in tasks_store:
        tasks_store[task_id]["canceled"] = True
        return {"status": "canceling"}
    raise HTTPException(status_code=404, detail="Task not found")
