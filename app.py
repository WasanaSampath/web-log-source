from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from datetime import datetime
import csv
import os

# -------------------------------------------------
# Path handling (CRITICAL for Windows)
# -------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE = os.path.join(LOG_DIR, "web_logins.csv")

os.makedirs(LOG_DIR, exist_ok=True)

# -------------------------------------------------
# App setup
# -------------------------------------------------
app = FastAPI()
templates = Jinja2Templates(directory=TEMPLATES_DIR)

# -------------------------------------------------
# Initialize CSV with headers (if not exists)
# -------------------------------------------------
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "timestamp",
            "username",
            "source_ip",
            "user_agent",
            "login_status"
        ])

# -------------------------------------------------
# Routes
# -------------------------------------------------
@app.get("/", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(
        "login.html",
        {"request": request, "message": ""}
    )


@app.post("/login", response_class=HTMLResponse)
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):
    # Collect request data
    client_ip = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent", "unknown")
    timestamp = datetime.utcnow().isoformat()

    # Dummy authentication logic (INTENTIONAL)
    if username == "admin" and password == "admin123":
        status = "SUCCESS"
        message = "Login successful"
    else:
        status = "FAILURE"
        message = "Invalid credentials"

    # -------------------------------------------------
    # Log EVERY attempt (SOC-style logging)
    # -------------------------------------------------
    with open(LOG_FILE, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            timestamp,
            username,
            client_ip,
            user_agent,
            status
        ])
        f.flush()  # ensures write on Windows

    return templates.TemplateResponse(
        "login.html",
        {"request": request, "message": message}
    )
