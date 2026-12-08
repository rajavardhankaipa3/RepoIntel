
import logging

from fastapi import APIRouter, HTTPException, Query

from backend.api.schemas import (
    ImpactRequest,
    SearchRequest,
    AskRequest,
    AskResponse,
    GraphResponse,
    RepositoryRequest
)

from backend.repository_manager import (
    repository_manager
)

from backend.database.history import (
    save_analysis,
    get_history,
    get_statistics
)


router = APIRouter(prefix="/api")

logger = logging.getLogger(__name__)


# Health check

@router.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "RepoIntel API",
        "version": "1.1.0"
    }


# List available repositories

@router.get("/repositories")
def list_repositories():

    with repository_manager.lock:

        return {
            "repositories": (
                repository_manager.list_repositories()
            ),
            "active_repository": (
                repository_manager.active_repository
            )
        }


# Load a repository

@router.post("/repository/load")
def load_repository(request: RepositoryRequest):

    try:

        return repository_manager.load_repository(
            request.repository
        )

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error


# Reindex active repository

@router.post("/repository/reindex")
def reindex_repository():

    return repository_manager.reindex()


# List modules

@router.get("/modules")
def list_modules():

    tools = repository_manager.get_tools()

    modules = sorted(tools.graph.nodes)

    return {
        "total_modules": len(modules),
        "modules": modules
    }


# Dependency graph

@router.get("/graph", response_model=GraphResponse)
def get_graph():

    tools = repository_manager.get_tools()

    graph = tools.graph

    return {
        "nodes": [
            {
                "id": node,
                "label": node,
                "file": graph.nodes[node]["file"]
            }
            for node in graph.nodes
        ],
        "edges": [
            {
                "source": source,
                "target": target
            }
            for source, target in graph.edges
        ]
    }


# Module inspection

@router.get("/module/{module}")
def inspect_module(module: str):

    tools = repository_manager.get_tools()

    metadata = tools.builder.metadata.get(module)

    if metadata is None:

        raise HTTPException(
            status_code=404,
            detail=f"Module '{module}' not found"
        )

    result = metadata.copy()

    result["file"] = tools.graph.nodes[module]["file"]

    return result


# Change impact analysis

@router.post("/impact")
def analyze_impact(request: ImpactRequest):

    tools = repository_manager.get_tools()

    if not request.module.strip():

        raise HTTPException(
            status_code=422,
            detail="Module cannot be blank"
        )

    try:

        return tools.impact.analyze(
            request.module.strip()
        )

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error


# Code search

@router.post("/search")
def search_code(request: SearchRequest):

    if not request.query.strip():

        raise HTTPException(
            status_code=422,
            detail="Query cannot be blank"
        )

    tools = repository_manager.get_tools()

    results = tools.retriever.search(
        request.query,
        request.top_k
    )

    return {
        "query": request.query,
        "total_results": len(results),
        "results": results
    }


# AI assistant

@router.post("/ask", response_model=AskResponse)
def ask_agent(request: AskRequest):

    if not request.question.strip():

        raise HTTPException(
            status_code=422,
            detail="Question cannot be blank"
        )

    try:

        with repository_manager.lock:

            agent = repository_manager.get_agent()

            result = agent.ask(
                request.question
            )

            try:

                save_analysis(result)

            except Exception as error:

                logger.error(
                    "History storage failed: %s",
                    type(error).__name__
                )

        return result

    except Exception as error:

        logger.error(
            "Agent request failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=503,
            detail="AI agent temporarily unavailable."
        ) from error


# Analysis history

@router.get("/history")
def analysis_history(
    limit: int = Query(default=20, ge=1, le=100)
):

    history = get_history(limit)

    return {
        "total": len(history),
        "history": history
    }


# Analysis statistics

@router.get("/statistics")
def analysis_statistics():

    return get_statistics()
