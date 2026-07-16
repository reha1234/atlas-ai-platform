from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.services.web_search_service import WebSearchService

router = APIRouter(prefix="/search", tags=["Web Search"])


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1)


class SearchResultItem(BaseModel):
    title: str
    body: str
    href: str


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResultItem]


@router.post(
    "/",
    response_model=SearchResponse,
    summary="Search the web for external knowledge",
)
def web_search(data: SearchRequest) -> SearchResponse:
    service = WebSearchService(max_results=5)
    results = service.search(data.query)

    if not results:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No search results found",
        )

    return SearchResponse(
        query=data.query,
        results=[SearchResultItem(**r) for r in results],
    )
