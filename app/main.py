from fastapi import FastAPI, Request,Depends
from fastapi.responses import JSONResponse
from app.routers import auth, users,site,work_item, comment,attachment
from app.db.database import Base, engine
from app.models import User, ConstructionSite, SiteMember, WorkItem,Comment,Attachment
from app.dependences.auth import get_current_user, require_admin
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(site.router)
app.include_router(work_item.router)
app.include_router(work_item.work_item_router)
app.include_router(comment.router)
app.include_router(attachment.router)

@app.get("/health")
def health_check( current_user: User = Depends(get_current_user)):
    return {
        "statusCode": 200,
        "error": None,
        "message": "API is running",
        "data": None
    }

@app.exception_handler(400)
async def bad_request_handler(request: Request, exc):
    return JSONResponse(
        status_code=400,
        content={
            "statusCode": 400,
            "error": "Bad Request",
            "message": str(exc.detail),
            "data": None
        }
    )


@app.exception_handler(403)
async def forbidden_handler(request: Request, exc):
    return JSONResponse(
        status_code=403,
        content={
            "statusCode": 403,
            "error": "Forbidden",
            "message": str(exc.detail),
            "data": None
        }

    )


@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={
            "statusCode": 404,
            "error": "Not Found",
            "message": str(exc.detail),
            "data": None
        }

    )