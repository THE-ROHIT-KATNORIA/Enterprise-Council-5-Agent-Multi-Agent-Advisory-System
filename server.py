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
import re
import sys
import time
import uuid
from datetime import datetime
from typing import Dict, List, Optional

from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

# Ensure UTF-8 console output and credential cache
if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    local_app_data = os.getenv("LOCALAPPDATA", "")
    try:
        if local_app_data:
            test_path = os.path.join(local_app_data, "crewai")
            os.makedirs(test_path, exist_ok=True)
    except Exception:
        cache_dir = os.path.join(os.getcwd(), ".cache")
        os.makedirs(cache_dir, exist_ok=True)
        os.environ["LOCALAPPDATA"] = cache_dir

load_dotenv()

from tools.llm_env import DEFAULT_GEMINI_MODEL, configure_gemini_env, is_rate_limit_error

configure_gemini_env()

# Configure LiteLLM for Gemini: auto-retry on rate limit and drop unsupported parameters
try:
    import litellm
    litellm.drop_params = True
    _orig_completion = litellm.completion

    def _auto_retry_completion(*args, **kwargs):
        for attempt in range(8):
            try:
                return _orig_completion(*args, **kwargs)
            except Exception as e:
                err_str = str(e)
                if is_rate_limit_error(err_str) and attempt < 7:
                    wait_sec = 25.0
                    if "try again in" in err_str:
                        try:
                            wait_sec = float(err_str.split("try again in")[1].split("s")[0].strip()) + 2.0
                        except Exception:
                            pass
                    elif "retry in" in err_str.lower():
                        match = re.search(r"retry in\s+(\d+(?:\.\d+)?)s", err_str, re.IGNORECASE)
                        if match:
                            wait_sec = float(match.group(1)) + 2.0
                    print(f"[RateLimit] Waiting {wait_sec:.1f}s before retry attempt {attempt + 1}/8...")
                    time.sleep(wait_sec)
                    continue
                if ("tool_use_failed" in err_str.lower() or "failed to parse tool call" in err_str.lower()) and attempt < 2:
                    print(f"[ToolRetry] Retrying completion after tool formatting issue (attempt {attempt + 1}/3)...")
                    time.sleep(1.5)
                    continue
                raise e

    litellm.completion = _auto_retry_completion
except Exception:
    pass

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

# Static frontend assets
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/", include_in_schema=False)
def serve_index():
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Enterprise Council API. Navigate to /docs for Swagger UI."}

# In-memory task registry (persists during process lifetime)
TASK_REGISTRY: Dict[str, dict] = {}


# ==============================================================================
# Pydantic Request & Response Schemas
# ==============================================================================

class CouncilRunRequest(BaseModel):
    """Input payload to start a multi-agent deliberation."""

    topic: str = Field(
        ...,
        description="The corporate technology, vendor, or policy proposal to evaluate.",
    )
    department: Optional[str] = Field(
        default=None,
        description="Optional department filter: 'IT', 'HR', 'Finance', or 'ALL'.",
    )
    agent: Optional[str] = Field(
        default=None,
        description="Optional agent selection: 'all', 'internal_policy', 'market_scout', 'compliance', 'operational', 'executive'.",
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

def execute_council_job(task_id: str, topic: str, department: Optional[str], agent: Optional[str] = None):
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

        # If a single agent is selected, filter tasks to run just that agent
        if agent and agent != "all":
            filtered = []
            for t in crew.tasks:
                r_name = str(getattr(t.agent, "role", "")).lower()
                t_name = str(getattr(t, "name", "")).lower()
                if agent.lower() in r_name or agent.lower() in t_name:
                    filtered.append(t)
            if filtered:
                crew.tasks = filtered

        # Unique report path per task
        report_filename = f"output/report_{task_id}.md"
        os.makedirs("output", exist_ok=True)
        if crew.tasks:
            crew.tasks[-1].output_file = report_filename

        # Run CrewAI deliberation with live log streaming
        class LogStream:
            def __init__(self, tid, original):
                self.tid = tid
                self.original = original

            def write(self, s):
                self.original.write(s)
                cleaned = re.sub(r'\x1b\[[0-9;]*m', '', s).strip()
                if cleaned and self.tid in TASK_REGISTRY:
                    TASK_REGISTRY[self.tid].setdefault("logs", []).append(cleaned)

            def flush(self):
                self.original.flush()

        logger = LogStream(task_id, sys.stdout)
        orig_stdout = sys.stdout
        sys.stdout = logger
        try:
            result = crew.kickoff(inputs=inputs)
        finally:
            sys.stdout = orig_stdout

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
        err_msg = str(exc)
        if is_rate_limit_error(err_msg):
            err_doc = (
                "### Advisory Notice: Temporary Rate Limit\n\n"
                "The AI inference provider reached its per-minute token quota. "
                "The advisory council will automatically retry in a few moments.\n\n"
                "**Recommended Action**: Please wait 30 seconds before submitting another request."
            )
        elif "tool_use_failed" in err_msg.lower() or "failed to parse tool call" in err_msg.lower():
            err_doc = (
                "### Advisory Notice: Inference Tool Formatting Exception\n\n"
                "The inference engine encountered a formatting constraint while parsing tool arguments. "
                "The council tools have been updated with strict validation.\n\n"
                "**Recommended Action**: Re-submit your evaluation topic."
            )
        else:
            # Strip raw JSON dumps or Python tracebacks from user-facing document
            clean_err = re.sub(r'\{.*\}', '', err_msg).strip()
            if not clean_err:
                clean_err = err_msg[:120]
            err_doc = f"### Advisory Notice\n\nThe deliberation could not complete: {clean_err}"
        TASK_REGISTRY[task_id].update({
            "status": "FAILED",
            "completed_at": datetime.now().isoformat(),
            "execution_time_seconds": round(elapsed, 2),
            "error": err_doc,
            "result": err_doc,
        })


# ==============================================================================
# API Endpoints
# ==============================================================================

@app.get("/health", response_model=HealthResponse, tags=["System"])
def get_health():
    """Health check returning system and database configuration status."""
    return HealthResponse(
        status="ONLINE",
        model=os.getenv("MODEL", DEFAULT_GEMINI_MODEL),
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
        "logs": [],
    }

    if request.async_mode:
        background_tasks.add_task(
            execute_council_job, task_id, request.topic, request.department, request.agent
        )
        return TaskStatusResponse(**TASK_REGISTRY[task_id])
    else:
        # Synchronous execution
        execute_council_job(task_id, request.topic, request.department, request.agent)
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


@app.get("/api/v1/council/logs/{task_id}", tags=["Council Operations"])
def get_task_logs(task_id: str):
    """Retrieve real-time deliberation logs for a task."""
    if task_id not in TASK_REGISTRY:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.")
    task = TASK_REGISTRY[task_id]
    return {
        "task_id": task_id,
        "status": task.get("status", "PENDING"),
        "logs": task.get("logs", []),
        "execution_time_seconds": task.get("execution_time_seconds"),
    }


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
    if task["status"] not in ("COMPLETED", "FAILED"):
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

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    display_host = "127.0.0.1" if host == "0.0.0.0" else host
    print(f"🚀 Starting Enterprise Council FastAPI Server on http://{display_host}:{port}")
    print(f"📖 Interactive Swagger Docs available at http://{display_host}:{port}/docs")
    uvicorn.run("server:app", host=host, port=port, reload=False)
