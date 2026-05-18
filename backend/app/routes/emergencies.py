from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def get_emergencies() -> dict:
    """Get list of active emergencies."""
    return {"emergencies": []}
