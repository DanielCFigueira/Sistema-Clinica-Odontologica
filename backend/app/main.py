from fastapi import FastAPI
from app.routers import auth

app = FastAPI(title="Prev Dentista API", version="0.1.0")

app.include_router(auth.router)

@app.get("/")
def root():
    return {"status": "ok", "service": "prev-dentista-api"}