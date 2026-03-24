from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(title="Word Statistics Service")
app.include_router(router)