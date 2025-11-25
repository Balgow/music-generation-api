import logging
from fastapi import FastAPI
from fastapi.responses import JSONResponse, ORJSONResponse
from contextlib import asynccontextmanager
from endpoints.routes import api_router
from repository.core import init_db
from schedulers.core import start_scheduler
from utils.logger import setup_logger 

logger = logging.getLogger("musicapi")

def create_app() -> FastAPI:
    @asynccontextmanager
    async def lifespan(_: FastAPI):
        await init_db()
        start_scheduler()
        setup_logger()
        yield
    
    app = FastAPI(lifespan=lifespan, default_response_class=ORJSONResponse)
    app.include_router(api_router)

    @app.get("/health/{uuid}")
    async def health(uuid: str):
        try:
            from config import UUID_TEST_CHECK
            if uuid == UUID_TEST_CHECK:
                return JSONResponse(status_code=200, content={"message": "OK"})
            else:
                logger.error(f"SOMEBODY TRIED TO ACCESS HEALTHCHECK WITH WRONG UUID {uuid}")
                return JSONResponse(status_code=403, content={"message": "Forbidden"})
        except Exception as e:
            logger.error(f"Healthcheck failed", exc_info=True)
            return JSONResponse(status_code=500, content={"message": "Error"})
    
    return app
