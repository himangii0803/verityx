from fastapi import APIRouter, HTTPException
from models import EntityGraphResponse, EntityNode, EntityEdge
from seed_data import DEMO_ENTITY_GRAPHS

router = APIRouter(prefix="/api/entity-graph", tags=["entity-graph"])


@router.get("/{case_id}", response_model=EntityGraphResponse)
def get_entity_graph(case_id: str):
    graph = DEMO_ENTITY_GRAPHS.get(case_id)
    if graph is None:
        raise HTTPException(
            status_code=404,
            detail=f"No entity relationship data available for {case_id}.",
        )
    return EntityGraphResponse(
        case_id=case_id,
        nodes=[EntityNode(**n) for n in graph["nodes"]],
        edges=[EntityEdge(**e) for e in graph["edges"]],
    )