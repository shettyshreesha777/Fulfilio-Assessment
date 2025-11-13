from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import products, webhooks
import os

# Create DB tables if not exist:
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Product Importer")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products.router, prefix="/api")
app.include_router(webhooks.router, prefix="/api")
