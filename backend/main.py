from fastapi import FastAPI
from app.routes import lifespan, router

app = FastAPI(title="NETPULSE LAN", lifespan=lifespan)
app.include_router(router)
