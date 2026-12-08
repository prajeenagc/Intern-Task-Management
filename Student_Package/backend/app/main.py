
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.router.auth_router import router as auth_router
from app.router.project_router import router as project_router
from app.router.task_router import router as task_router

from app.graphql.graphql_router import graphql_app


app = FastAPI(title="Intern Task Management API")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Close the GraphQL database session after each request.
@app.middleware("http")
async def close_graphql_db(request, call_next):
    try:
        response = await call_next(request)
        return response
    finally:
        db = getattr(request.state, "graphql_db", None)

        if db is not None:
            db.close()


# REST endpoints
app.include_router(auth_router)
app.include_router(project_router)
app.include_router(task_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}


# GraphQL endpoint
app.mount("/graphql", graphql_app)
