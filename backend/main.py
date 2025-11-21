from fastapi import FastAPI
# from routers import budget_router, procurement_router, expense_router, cross_channel_router
from backend.routers import (
    ai_router,
    budget_router,
    procurement_router,
    expense_router,
    cross_channel_router,
    upload_router,
    analyzer_router
)

app = FastAPI(title="SAFARI AI Backend")

app.include_router(ai_router.router)
app.include_router(budget_router.router)
app.include_router(procurement_router.router)
app.include_router(expense_router.router)
app.include_router(cross_channel_router.router)
app.include_router(upload_router.router)
app.include_router(analyzer_router.router)

@app.get("/")
def home():
    return {"status": "SAFARI AI backend running"}

