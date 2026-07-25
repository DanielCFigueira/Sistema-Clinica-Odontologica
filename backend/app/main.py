from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, configuracoes, cadastros, atendimentos, relatorios

app = FastAPI(title="Prev Dentista API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(configuracoes.router)
app.include_router(cadastros.router)
app.include_router(atendimentos.router)
app.include_router(relatorios.router)

@app.get("/")
def root():
    return {"status": "ok", "service": "prev-dentista-api", "version": "1.0.0"}