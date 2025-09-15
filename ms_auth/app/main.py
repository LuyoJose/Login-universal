from fastapi import FastAPI

# 👇 usa imports ABSOLUTOS dentro del paquete ms_auth
from ms_auth.app.core.config import settings
from ms_auth.app.db.session import init_db
from ms_auth.app.api.v1 import auth as auth_router_module

import redis


def create_app() -> FastAPI:
    app = FastAPI(title="ms_auth", version="0.1.0")

    # Rutas
    app.include_router(auth_router_module.router, prefix="/api/v1", tags=["auth"])

    @app.on_event("startup")
    def on_startup():
        # Inicializa DB (crea tablas, etc.)
        init_db()

        # Probar conexión a Redis
        try:
            if settings.REDIS_URI:
                r = redis.from_url(settings.REDIS_URI, decode_responses=True)
            else:
                r = redis.Redis(
                    host=settings.REDIS_HOST,
                    port=settings.REDIS_PORT,
                    password=settings.REDIS_PASSWORD,   # ahora existe en Settings
                    decode_responses=True,
                )
            r.ping()
            print("✅ Conexión a Redis exitosa")
        except Exception as e:
            print(f"❌ Error conectando a Redis: {e}")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()