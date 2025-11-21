from fastapi import APIRouter

router = APIRouter(prefix="/procurement", tags=["Procurement"])

@router.post("/analyze")
async def analyze_procurement(data: list[dict]):
    return {"status": "Procurement analysis working!"}
