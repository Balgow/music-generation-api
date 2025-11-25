from fastapi import APIRouter
from .auth.router import router as auth_router
from .sonic.router import router as sonic_router

api_router = APIRouter(prefix = '/api/v1')

api_router.include_router(auth_router, prefix='/auth', tags=['Authentication'])
api_router.include_router(sonic_router, prefix='/sonic', tags=['Sonic Generation'])