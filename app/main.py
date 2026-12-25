from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse, JSONResponse, HTMLResponse

from app.database import Base, engine
import app.models
from app.routers import auth, habits, api, import_, admin
from app.exceptions import NotAuthenticatedError, AccessDeniedError, AppError
from app.dependencies import optional_user

app = FastAPI(title="Habit Tracker")


Base.metadata.create_all(bind=engine)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="app/templates")

app.include_router(auth.router)
app.include_router(habits.router)
app.include_router(api.router)
app.include_router(import_.router)
app.include_router(admin.router)

@app.exception_handler(NotAuthenticatedError)
async def not_auth_handler(request: Request, exc: NotAuthenticatedError):
    if request.url.path.startswith("/api"):
        return JSONResponse({"detail": exc.detail}, status_code=401)
    return RedirectResponse("/login", status_code=303)


@app.exception_handler(AccessDeniedError)
async def access_denied_handler(request: Request, exc: AccessDeniedError):
    if request.url.path.startswith("/api"):
        return JSONResponse({"detail": exc.detail}, status_code=403)
    return templates.TemplateResponse(
        request=request,
        name="error.html",
        context={"message": exc.detail, "code": 403, "user": None},
        status_code=403
    )


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)


@app.get("/", response_class=HTMLResponse)
def index(request: Request, user=Depends(optional_user)):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"user": user}
    )


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "user": None})


@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request, "user": None})