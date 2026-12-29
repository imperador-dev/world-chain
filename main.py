
import os
import logging
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# --------------------------------------------------
# WORLD CHAIN — API SERVER
# --------------------------------------------------

APP_NAME = "WORLD CHAIN"
APP_VERSION = "1.0.0"
CHAIN_ID = os.getenv("WORLD_CHAIN_ID", "world-chain-1")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("world-chain")

app = FastAPI(
    title="WORLD CHAIN API",
    description="Blockchain network API and explorer services.",
    version=APP_VERSION,
)

# Configure allowed frontend origins.
allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "https://world-chain-explorer.pages.dev"
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "OPTIONS"],
    allow_headers=["*"],
)

STARTED_AT = datetime.now(timezone.utc)


# --------------------------------------------------
# RESPONSE HELPERS
# --------------------------------------------------

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def unavailable(resource: str) -> dict[str, Any]:
    return {
        "available": False,
        "message": f"{resource} is not connected to a blockchain node."
    }


# --------------------------------------------------
# ROOT
# --------------------------------------------------

@app.get("/")
async def root():
    return {
        "name": APP_NAME,
        "service": "Blockchain API",
        "version": APP_VERSION,
        "chain_id": CHAIN_ID,
        "status": "API_ONLINE",
        "documentation": "/docs",
        "health": "/health",
    }


# --------------------------------------------------
# HEALTH
# --------------------------------------------------

@app.get("/health")
async def health():
    """
    API health only.
    This does NOT mean the blockchain network is online.
    """

    return {
        "service": APP_NAME,
        "api_status": "online",
        "network_status": "not_connected",
        "chain_id": CHAIN_ID,
        "node_connected": False,
        "latest_block_height": None,
        "total_transactions": None,
        "validators_count": None,
        "node_version": None,
        "latest_block_time": None,
        "checked_at": utc_now(),
        "uptime_seconds": int(
            (datetime.now(timezone.utc) - STARTED_AT).total_seconds()
        ),
    }


# --------------------------------------------------
# BLOCKS
# --------------------------------------------------

@app.get("/blocks")
async def get_blocks(
    limit: int = Query(default=20, ge=1, le=100)
):
    return {
        "blocks": [],
        "count": 0,
        "limit": limit,
        "available": False,
        "message": "No blockchain node is connected yet."
    }


# --------------------------------------------------
# TRANSACTIONS
# --------------------------------------------------

@app.get("/transactions")
async def get_transactions(
    limit: int = Query(default=30, ge=1, le=100)
):
    return {
        "transactions": [],
        "count": 0,
        "limit": limit,
        "available": False,
        "message": "No blockchain node is connected yet."
    }


# --------------------------------------------------
# VALIDATORS
# --------------------------------------------------

@app.get("/validators")
async def get_validators():
    return {
        "validators": [],
        "count": 0,
        "available": False,
        "message": "Validator information is not available until a node is connected."
    }


# --------------------------------------------------
# SEARCH
# --------------------------------------------------

@app.get("/search")
async def search_blockchain(
    q: str = Query(min_length=1, max_length=256)
):
    return JSONResponse(
        status_code=404,
        content={
            "found": False,
            "query": q,
            "message": "No blockchain node is connected. Search is unavailable."
        }
    )


# --------------------------------------------------
# ADDRESS
# --------------------------------------------------

@app.get("/address/{address}")
async def get_address(address: str):
    if not address or len(address) > 256:
        raise HTTPException(
            status_code=400,
            detail="Invalid address."
        )

    return JSONResponse(
        status_code=503,
        content={
            "available": False,
            "address": address,
            "message": "Address data is unavailable because no blockchain node is connected."
        }
    )


# --------------------------------------------------
# STATISTICS
# --------------------------------------------------

@app.get("/statistics")
async def get_statistics():
    return {
        "chain_id": CHAIN_ID,
        "network_status": "not_connected",
        "block_height": None,
        "total_transactions": None,
        "validators_count": None,
        "available": False,
        "message": "Network statistics require a connected blockchain node."
    }


# --------------------------------------------------
# ERROR HANDLING
# --------------------------------------------------

@app.exception_handler(Exception)
async def internal_error_handler(request, exc):
    logger.exception("Unhandled API error: %s", exc)

    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "service": APP_NAME
        }
    )


# --------------------------------------------------
# STARTUP
# --------------------------------------------------

@app.on_event("startup")
async def startup_event():
    logger.info("%s API starting", APP_NAME)
    logger.info("Chain ID: %s", CHAIN_ID)
    logger.info("No blockchain node is connected yet.")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("%s API shutting down", APP_NAME)
