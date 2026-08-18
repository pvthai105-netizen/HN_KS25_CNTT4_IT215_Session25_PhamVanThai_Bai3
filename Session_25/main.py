from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from database import Base, engine

from routers.submissions import router as submission_router


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Online Assignment Submission API",
    version="1.0.0",
)


app.include_router(
    submission_router
)


app.mount(
    "/storage",
    StaticFiles(directory="storage"),
    name="storage"
)


@app.get("/")
def root():
    return {
        "message": "Assignment Submission API is running"
    }