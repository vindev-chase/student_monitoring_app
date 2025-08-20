import argparse
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from app.config import get_settings
from app.database import init_db
from app.api.v1 import routes_students, routes_subjects, routes_sections, routes_admin, routes_sync
from app.ui import routes as ui_routes

settings = get_settings()
app = FastAPI(title="Student Monitoring Database")

# Templates
templates = Jinja2Templates(directory="app/ui/templates")
app.state.templates = templates

# Simple session middleware (used for login cookie; JWT is stored client-side)
app.add_middleware(SessionMiddleware, secret_key=settings.CSRF_SECRET)

# Mount API routers
app.include_router(routes_students.router, prefix="/api/v1")
app.include_router(routes_subjects.router, prefix="/api/v1")
app.include_router(routes_sections.router, prefix="/api/v1")
app.include_router(routes_admin.router, prefix="/api/v1")
app.include_router(routes_sync.router, prefix="/api/v1")
# UI routes
app.include_router(ui_routes.router)

# Optional CLI: python -m app.main --init-db
def _cli():
    parser = argparse.ArgumentParser()
    parser.add_argument("--init-db", action="store_true", help="Create DB tables")
    args = parser.parse_args()
    if args.init_db:
        init_db()
        print("DB tables created.")
    else:
        parser.print_help()

if __name__ == "__main__":
    _cli()
