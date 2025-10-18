from fastapi import FastAPI, APIRouter,Depends # APIRouter is used to group routes (endpoints) together, instead of putting everything in one place
import os
from helpers import get_settings, Settings


''''
Creates a router instance named base_router.

to be used in the main.py as base_router will have all the endpoints of my APIs

prefix="/api/v1" means all routes in this file will start with /api/v1.
Example: /api/v1/ instead of just /.

tags=["api_v1"] helps group routes in the auto-generated Swagger UI docs.

Tags are labels you assign to a group of related endpoints (routes).
They are only used for documentation and organization — they don’t affect the logic or routing.

'''


base_router = APIRouter(
    prefix="/api/v1",
    tags=["api_v1"],
)

@base_router.get("/")
async def welcome(app_settings:Settings = Depends(get_settings)):
    app_name = app_settings.APP_NAME
    app_version = app_settings.APP_VERSION

    return {
        "app_name": app_name,
        "app_version": app_version,
    }