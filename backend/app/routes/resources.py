from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def get_resources() -> dict:
    """Get list of available resources."""
    return {"resources": []}
