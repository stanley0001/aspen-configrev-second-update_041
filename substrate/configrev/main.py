from fastapi import FastAPI

from configrev.routes import auth as auth_routes
from configrev.routes import configs as configs_routes


app = FastAPI(title="configrev")
app.include_router(auth_routes.router)
app.include_router(configs_routes.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
