from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from src.api.routes import router
from src.core.config import settings
from src.sales_analysis.visualize import router as viz_router

app = FastAPI( 
    title=settings.app_name,
)

app.include_router(router)
app.include_router(viz_router)


@app.get("/")
async def root():
    return RedirectResponse(url="/api/visualizations")