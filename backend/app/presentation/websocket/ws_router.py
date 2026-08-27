import jwt
from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.infrastructure.auth.tokens import decode_access_token
from app.infrastructure.repositories.channel_repository_pg import PgChannelRepository
from app.presentation.websocket.connection_manager import manager

router = APIRouter()
_channel_repo = PgChannelRepository()


@router.websocket("/ws/channels/{channel_id}")
async def channel_websocket(websocket: WebSocket, channel_id: str, token: str = Query(...)):
    # El WebSocket nativo del navegador no permite mandar headers custom, por
    # eso el JWT va como query param aquí (decisión de alcance documentada en
    # DECISIONS.md). El actor sigue viniendo del token, nunca de la URL.
    try:
        payload = decode_access_token(token)
    except jwt.InvalidTokenError:
        await websocket.close(code=4401)
        return

    actor_id = payload["sub"]
    if not _channel_repo.is_member(actor_id, channel_id):
        await websocket.close(code=4403)
        return

    await manager.connect(channel_id, websocket)
    try:
        while True:
            # El envío de mensajes pasa por POST /channels/{id}/messages, no
            # por este socket; solo escuchamos para detectar la desconexión.
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(channel_id, websocket)
