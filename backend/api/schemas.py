
from typing import Any

from pydantic import BaseModel, Field, ConfigDict


class ImpactRequest(BaseModel):

    module: str = Field(
        min_length=1,
        max_length=500,
        examples=["database"]
    )


class SearchRequest(BaseModel):

    query: str = Field(
        min_length=1,
        max_length=2000,
        examples=["login username"]
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=10
    )


class AskRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=4000,
        examples=[
            "What happens if I modify database.py?"
        ]
    )


class AskResponse(BaseModel):

    question: str
    answer: str

    tools_used: list[dict[str, Any]]

    tool_calls: int

    evidence: list[dict[str, Any]]

    synthesis_used: bool

    execution_time: float


class GraphNode(BaseModel):

    id: str
    label: str
    file: str


class GraphEdge(BaseModel):

    source: str
    target: str


class GraphResponse(BaseModel):

    nodes: list[GraphNode]

    edges: list[GraphEdge]

class RepositoryRequest(BaseModel):

    repository: str = Field(
        min_length=1,
        max_length=200
    )