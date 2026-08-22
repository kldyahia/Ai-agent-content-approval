from fastapi import FastAPI

from fastapi import FastAPI

from api.routes import router


app = FastAPI(
    title="Kayfa Content Approval Pipeline",
    description="Backend API for the content approval workflow",
    version="1.0.0",
)

app.include_router(router)