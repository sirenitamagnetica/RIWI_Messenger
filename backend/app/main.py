from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.infrastructure.database.connection import close_pool, open_pool
from app.presentation.api.error_handlers import register_error_handlers
from app.presentation.api.middleware import CorrelationIdMiddleware
from app.presentation.api.routers import auth, channels, copilot, messages, users
from app.presentation.websocket.ws_router import router as ws_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    open_pool()
    yield
    close_pool()


app = FastAPI(title="RIWI Internal Messenger", version="0.1.0", lifespan=lifespan)

app.add_middleware(CorrelationIdMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_error_handlers(app)

app.include_router(auth.router)
app.include_router(channels.router)
app.include_router(messages.router)
app.include_router(users.router)
app.include_router(copilot.router)
app.include_router(ws_router)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}
