import os
from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

# Setup templates directory
templates_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "templates")
templates = Jinja2Templates(directory=templates_dir)

router = APIRouter(include_in_schema=False)

@router.get("/")
def home_view(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"active_page": "home"})

@router.get("/report")
def report_view(request: Request):
    return templates.TemplateResponse(request=request, name="report.html", context={"active_page": "report"})

@router.get("/map")
def map_view(request: Request):
    return templates.TemplateResponse(request=request, name="map.html", context={"active_page": "map"})

@router.get("/admin")
def admin_view(request: Request):
    return templates.TemplateResponse(request=request, name="admin.html", context={"active_page": "admin"})

@router.get("/track")
def track_view(request: Request):
    return templates.TemplateResponse(request=request, name="track.html", context={"active_page": "track"})
