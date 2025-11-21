from fastapi import APIRouter

router = APIRouter(prefix="/budget", tags=["Budget"])

@router.post("/analyze")
async def analyze_budget(data: list[dict]):
    # placeholder until real logic added
    return {"status": "Budget analysis working!"}
