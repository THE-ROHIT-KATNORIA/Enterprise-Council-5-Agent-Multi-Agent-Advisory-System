"""
Enterprise Council Multi-Agent FastAPI Service
==============================================

Provides a production REST API for kicking off, monitoring, and retrieving
reports from the 5-Agent Enterprise Council multi-agent system.

Endpoints:
    GET  /health                   - Health check and system metadata
    GET  /api/v1/departments       - List supported department filters
    POST /api/v1/council/run       - Kick off council deliberation (async or sync)
    GET  /api/v1/council/tasks     - List all deliberation tasks
    GET  /api/v1/council/status/{id}- Check progress of a task
    GET  /api/v1/council/report/{id}- Retrieve final executive markdown report
"""

import os
import sys
import time
import uuid
from datetime import datetime
from typing import Dict, List, Optional

from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

# Ensure UTF-8 console output
if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

load_dotenv()

# FastAPI App setup
app = FastAPI(
    title="Enterprise Council Multi-Agent API",
    description=(
        "Production REST API for orchestrating the 5-Agent Enterprise Council "
        "powered by CrewAI and LlamaIndex Hybrid PGVector RAG."
    ),
    version="1.0.0",
)

# Enable CORS for web dashboards
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory task registry (persists during process lifetime)
TASK_REGISTRY: Dict[str, dict] = {}


# ==============================================================================
# Pydantic Request & Response Schemas
# ==============================================================================

class CouncilRunRequest(BaseModel):
    """Input payload to start a multi-agent deliberation."""

    topic: str = Field(
        ...,
        example="Adopting Cloud SaaS for Employee Expense Management",
        description="The corporate technology, vendor, or policy proposal to evaluate.",
    )
    department: Optional[str] = Field(
        default=None,
        example="IT",
        description="Optional department filter: 'IT', 'HR', 'Finance', or 'ALL'.",
    )
    async_mode: bool = Field(
        default=True,
        description="If True, runs in the background and returns a task ID immediately.",
    )


class TaskStatusResponse(BaseModel):
    """Status details for a council deliberation task."""

    task_id: str
    topic: str
    department: Optional[str]
    status: str  # PENDING, RUNNING, COMPLETED, FAILED
    created_at: str
    completed_at: Optional[str] = None
    execution_time_seconds: Optional[float] = None
    error: Optional[str] = None
    report_preview: Optional[str] = None


class HealthResponse(BaseModel):
    """System health and configuration overview."""

    status: str
    model: str
    postgres_host: str
    postgres_db: str
    rag_tool_configured: bool
    council_agents: List[str]


# ==============================================================================
# Background Execution Worker
# ==============================================================================

def execute_council_job(task_id: str, topic: str, department: Optional[str]):
    """Background worker that runs the CrewAI multi-agent council."""
    from crewai.project.crew_loader import load_crew

    TASK_REGISTRY[task_id]["status"] = "RUNNING"
    start_time = time.time()

    try:
        crew, _ = load_crew("crew.jsonc")

        # Configure task inputs
        inputs = {"topic": topic}
        if department:
            inputs["department"] = department

        # Unique report path per task
        report_filename = f"output/report_{task_id}.md"
        os.makedirs("output", exist_ok=True)
        if crew.tasks:
            crew.tasks[-1].output_file = report_filename

        # Run CrewAI deliberation
        result = crew.kickoff(inputs=inputs)
        result_text = str(result)

        # Also copy to the main output file
        with open("output/executive_decision_report.md", "w", encoding="utf-8") as f:
            f.write(result_text)

        elapsed = time.time() - start_time
        TASK_REGISTRY[task_id].update({
            "status": "COMPLETED",
            "completed_at": datetime.now().isoformat(),
            "execution_time_seconds": round(elapsed, 2),
            "report_path": report_filename,
            "report_preview": result_text[:500] + ("..." if len(result_text) > 500 else ""),
            "result": result_text,
        })

    except Exception as exc:
        elapsed = time.time() - start_time
        TASK_REGISTRY[task_id].update({
            "status": "FAILED",
            "completed_at": datetime.now().isoformat(),
            "execution_time_seconds": round(elapsed, 2),
            "error": str(exc),
        })


# ==============================================================================
# API Endpoints
# ==============================================================================

@app.get("/health", response_model=HealthResponse, tags=["System"])
def get_health():
    """Health check returning system and database configuration status."""
    return HealthResponse(
        status="ONLINE",
        model=os.getenv("MODEL", "ollama/llama3.2"),
        postgres_host=os.getenv("POSTGRES_HOST", "localhost"),
        postgres_db=os.getenv("POSTGRES_DB", "katnoria_RAG"),
        rag_tool_configured=True,
        council_agents=[
            "Senior Enterprise Policy & Internal Intelligence Specialist",
            "Global Technology & Market Intelligence Scout",
            "Corporate Governance & Risk Assessment Auditor",
            "Operational Efficiency & Human Capital Analyst",
            "Chief Strategy & Executive Communications Officer",
        ],
    )


@app.get("/api/v1/departments", tags=["Metadata"])
def list_departments():
    """Returns available department filters for internal policy retrieval."""
    return {
        "departments": ["IT", "HR", "Finance", "ALL"],
        "description": "Specify a department to constrain LlamaIndex RAG retrieval.",
    }


@app.post("/api/v1/council/run", response_model=TaskStatusResponse, tags=["Council Operations"])
def start_deliberation(request: CouncilRunRequest, background_tasks: BackgroundTasks):
    """
    Kick off a 5-Agent Enterprise Council deliberation on any corporate proposal.
    
    If async_mode=True, returns immediately with a task_id to poll status.
    """
    task_id = str(uuid.uuid4())[:8]
    created_at = datetime.now().isoformat()

    TASK_REGISTRY[task_id] = {
        "task_id": task_id,
        "topic": request.topic,
        "department": request.department,
        "status": "PENDING",
        "created_at": created_at,
        "completed_at": None,
        "execution_time_seconds": None,
        "error": None,
        "report_preview": None,
        "result": None,
    }

    if request.async_mode:
        background_tasks.add_task(
            execute_council_job, task_id, request.topic, request.department
        )
        return TaskStatusResponse(**TASK_REGISTRY[task_id])
    else:
        # Synchronous execution
        execute_council_job(task_id, request.topic, request.department)
        return TaskStatusResponse(**TASK_REGISTRY[task_id])


@app.get("/api/v1/council/tasks", response_model=List[TaskStatusResponse], tags=["Council Operations"])
def list_all_tasks():
    """List all council deliberation tasks and their current statuses."""
    return [TaskStatusResponse(**t) for t in TASK_REGISTRY.values()]


@app.get("/api/v1/council/status/{task_id}", response_model=TaskStatusResponse, tags=["Council Operations"])
def get_task_status(task_id: str):
    """Retrieve current progress, execution status, and preview of a task."""
    if task_id not in TASK_REGISTRY:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.")
    return TaskStatusResponse(**TASK_REGISTRY[task_id])


@app.get("/api/v1/council/report/{task_id}", tags=["Council Operations"])
def get_task_report(
    task_id: str,
    raw_markdown: bool = Query(
        False, description="Return raw text/markdown instead of JSON."
    ),
):
    """
    Retrieve the full executive decision report generated by the council.
    Supports both JSON and raw markdown output.
    """
    if task_id not in TASK_REGISTRY:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.")

    task = TASK_REGISTRY[task_id]
    if task["status"] != "COMPLETED":
        raise HTTPException(
            status_code=400,
            detail=f"Task '{task_id}' is not complete yet (Current status: {task['status']}).",
        )

    result_text = task.get("result", "")
    if raw_markdown:
        return PlainTextResponse(content=result_text, media_type="text/markdown")

    return {
        "task_id": task_id,
        "topic": task["topic"],
        "department": task["department"],
        "completed_at": task["completed_at"],
        "execution_time_seconds": task["execution_time_seconds"],
        "report_markdown": result_text,
    }


# ==============================================================================
# Standalone CLI Entrypoint
# ==============================================================================

if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", 8000))
    print(f"🚀 Starting Enterprise Council FastAPI Server on http://127.0.0.1:{port}")
    print(f"📖 Interactive Swagger Docs available at http://127.0.0.1:{port}/docs")
    uvicorn.run("server:app", host="127.0.0.1", port=port, reload=False)
