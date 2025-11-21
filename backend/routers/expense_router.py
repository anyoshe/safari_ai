from fastapi import APIRouter

router = APIRouter(prefix="/expense", tags=["Expenses"])

@router.post("/analyze")
async def analyze_expenses(data: list[dict]):
    return {"status": "Expense analysis working!"}
