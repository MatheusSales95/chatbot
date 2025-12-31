from fastapi import FastAPI
from src.config import settings
from src.api.routes import router

app = FastAPI(
    title=settings.app.get('name', "descrEVE Bot"),
    version=settings.app.get('version', "2.0"),
    description=settings.app.get('description', "")
)

# Inclui as rotas
app.include_router(router, prefix="/api/v1")


@app.get("/")
def health_check():
    return {"status": "online", "env": "descrEVE_v2"}
