"""
LlamaIndex Enterprise RAG Tool
===============================

Connects CrewAI agents to the enterprise PostgreSQL Hybrid RAG engine in E:\\LlamaIndex.
Provides internal document search across IT Security, HR Leave, and Employee Policies.
"""

import os
import sys
from typing import Optional
from crewai.tools import BaseTool
from pydantic import BaseModel, Field

# Ensure E:\LlamaIndex is in Python path for direct imports
LLAMAINDEX_DIR = os.getenv("LLAMAINDEX_PROJECT_DIR", r"E:\LlamaIndex")
if LLAMAINDEX_DIR not in sys.path:
    sys.path.insert(0, LLAMAINDEX_DIR)


class RAGSearchInput(BaseModel):
    """Input schema for the internal RAG search tool."""

    query: str = Field(
        ...,
        description="The topic or question to search in internal company documents (IT, HR, Finance).",
    )
    department: Optional[str] = Field(
        default=None,
        description="Optional department filter: 'IT', 'HR', 'Finance', or 'ALL'.",
    )


class LlamaIndexRAGTool(BaseTool):
    """Searches internal company documents using LlamaIndex Hybrid PGVector RAG."""

    name: str = "enterprise_rag_search"
    description: str = (
        "Search internal company documents, including IT Security Policy, HR Leave Policy, "
        "and Employee Handbooks. Use this tool for ground-truth company rules, compliance, "
        "and internal governance guidelines."
    )
    args_schema: type[BaseModel] = RAGSearchInput

    # Internal cache for loaded RAG components
    _engine_cache: dict = {}

    def _get_query_engine(self, department: Optional[str] = None):
        """Loads and caches the hybrid RAG query engine."""
        dept_key = (department or "ALL").upper()
        if dept_key in self._engine_cache:
            return self._engine_cache[dept_key]

        # Import LlamaIndex components directly from existing workspace
        orig_dir = os.getcwd()
        try:
            os.chdir(LLAMAINDEX_DIR)
            from config.settings import configure_llm
            from retrieval.vector_store import build_or_load_index
            from engine.postprocessors import build_postprocessors
            from engine.rag_engine import create_rag_engine
            from llama_index.core.vector_stores import MetadataFilter, MetadataFilters

            # Initialize global LLM settings and vector store
            configure_llm()
            index, nodes = build_or_load_index()
            reranker, sim_filter = build_postprocessors()

            # Apply department filter if specified
            filters = None
            if department and department.upper() in {"IT", "HR", "FINANCE"}:
                dept_val = "Finance" if department.upper() == "FINANCE" else department.upper()
                filters = MetadataFilters(filters=[MetadataFilter(key="department", value=dept_val)])

            # Build query engine (Dense PGVector + Sparse BM25 + BGE Reranker)
            engine, _ = create_rag_engine(
                "query", index, nodes, reranker, sim_filter, filters=filters
            )
            self._engine_cache[dept_key] = engine
            return engine
        finally:
            os.chdir(orig_dir)

    def _run(self, query: str, department: Optional[str] = None) -> str:
        """Executes the search and formats the response with document citations."""
        try:
            engine = self._get_query_engine(department)
            response = engine.query(query)
            answer = str(response)

            # Extract source document citations from response nodes
            sources = []
            if hasattr(response, "source_nodes") and response.source_nodes:
                for node in response.source_nodes[:3]:
                    doc_name = node.node.metadata.get("file_name", "Internal Document")
                    page = node.node.metadata.get("page_label")
                    citation = f"{doc_name} (Page {page})" if page else doc_name
                    if citation not in sources:
                        sources.append(citation)

            # Append source citations if available
            dept_tag = department.upper() if department else "General"
            if sources:
                answer += f"\n\n**Internal Citations**: {', '.join(sources)} | **Scope**: {dept_tag}"

            return answer

        except Exception as exc:
            # Graceful error reporting so agents don't crash if database is temporarily offline
            return (
                f"Notice: Internal RAG retrieval encountered an issue ({str(exc)}). "
                "Proceeding with standard organizational compliance principles."
            )


# Rebuild Pydantic schema for CrewAI tool compatibility
LlamaIndexRAGTool.model_rebuild()
