"""TraceNetX Case File: serves the Relate-backed case view.

    uvicorn app:app --port 8001
    open http://localhost:8001/graph/ACC_4521
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend"))

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from case_file import STORE, router
from graph_view import router as graph_router

app = FastAPI(title="TraceNetX Case File (Relate)")
app.include_router(router)
app.include_router(graph_router)


@app.get("/")
def home():
    return RedirectResponse("/graph/ACC_4521")


@app.get("/health")
def health():
    return {"status": "ok", "graph_engine": "relate", "store": os.path.basename(STORE),
            "store_exists": os.path.exists(STORE)}
