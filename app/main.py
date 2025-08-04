from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware
import os
import tempfile
from app.auth import router as auth_router

service_account_json = os.getenv("GCP_SERVICE_ACCOUNT_JSON")
if service_account_json:
    if service_account_json.startswith("'") or service_account_json.startswith('"'):
        service_account_json = service_account_json[1:-1]
    with tempfile.NamedTemporaryFile(delete=False, mode="w", suffix=".json") as f:
        f.write(service_account_json)
        temp_json_path = f.name
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = temp_json_path

from fastapi import FastAPI
from app.routes import animation_routes

app = FastAPI()
app.include_router(animation_routes.router, prefix="/animation")
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SESSION_SECRET_KEY", "super-secret-key"))
app.include_router(auth_router)