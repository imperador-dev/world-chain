
import logging
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from core.chain import Blockchain
from core.genesis import GENESIS_BLOCK

# --------------------------------------------------
# WORLD CHAIN — EDUCATIONAL API
# --------------------------------------------------

APP_NAME = "WORLD CHAIN"
APP_VERSION = "1.1.0"
CHAIN_ID = "world-chain-devnet"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("world-chain")

app = FastAPI(
    title="WORLD CHAIN API",
    description="Educational blockchain explorer API.",
    version=APP_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://world-chain-explorer.pages.dev"
    ],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)

STARTED_AT = datetime.now(timezone.utc)

# --------------------------------------------------
# LOCAL EDUCATIONAL CHAIN
# --------------------------------------------------

chain = Blockchain()
chain.add_block(GENESIS_BLOCK)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def serialize_block(block) -> dict[str, Any]:
    return {
        "index": block.index,
        "timestamp": block.timestamp,
        "transactions": list(block.transactions),
        "previous_hash": block.previous_hash,
        "nonce": block.nonce,
        "hash": block.calculate_hash(),
    }


def all_transactions() -> list[dict[str, Any]]:
    result = []

    for block in chain.blocks:
        for position, transaction in enumerate(block.transactions):
            result.append({
                **transaction,
                "block_index": block.index,
                "transaction_position": position,
            })

    return result


# --------------------------------------------------
# ROOT
# --------------------------------------------------

@app.get("/")
async def root():
    return {
        "name": APP_NAME,
        "service": "Educational Blockchain API",
        "version": APP_VERSION,
        "chain_id": CHAIN_ID,
        "status": "API_ONLINE",
        "network_status": "LOCAL_DEMO",
        "documentation": "/docs",
        "health": "/health",
    }


# --------------------------------------------------
# HEALTH
# --------------------------------------------------

@app.get("/health")
async def health():
    latest = chain.latest_block()

    return {
        "service": APP_NAME,
        "api_status": "online",
        "network_status": "local_demo",
        "chain_id": CHAIN_ID,
        "node_connected": False,
        "chain_valid": chain.is_valid(),
        "latest_block_height": latest.index if latest else None,
        "total_blocks": len(chain),
        "total_transactions": len(all_transactions()),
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
    selected = list(reversed(chain.blocks[-limit:]))

    return {
        "blocks": [serialize_block(block) for block in selected],
        "count": len(selected),
        "total_blocks": len(chain),
        "available": True,
        "network_status": "local_demo",
    }


@app.get("/blocks/{height}")
async def get_block(height: int):
    for block in chain.blocks:
        if block.index == height:
            return serialize_block(block)

    raise HTTPException(
        status_code=404,
        detail="Block not found."
    )


# --------------------------------------------------
# TRANSACTIONS
# --------------------------------------------------

@app.get("/transactions")
async def get_transactions(
    limit: int = Query(default=30, ge=1, le=100)
):
    transactions = all_transactions()
    selected = list(reversed(transactions[-limit:]))

    return {
        "transactions": selected,
        "count": len(selected),
        "total_transactions": len(transactions),
        "available": True,
        "network_status": "local_demo",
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
        "message": "No validator nodes are connected.",
    }


# --------------------------------------------------
# SEARCH
# --------------------------------------------------

@app.get("/search")
async def search_blockchain(
    q: str = Query(min_length=1, max_length=256)
):
    query = q.strip().lower()

    for block in chain.blocks:
        block_hash = block.calculate_hash()

        if query == str(block.index) or query == block_hash.lower():
            return {
                "found": True,
                "type": "block",
                "result": serialize_block(block),
            }

    for transaction in all_transactions():
        if query == str(transaction.get("type", "")).lower():
            return {
                "found": True,
                "type": "transaction",
                "result": transaction,
            }

    return {
        "found": False,
        "query": q,
        "message": "No matching demo record found.",
    }


# --------------------------------------------------
# STATISTICS
# --------------------------------------------------

@app.get("/statistics")
async def get_statistics():
    latest = chain.latest_block()

    return {
        "chain_id": CHAIN_ID,
        "network_status": "local_demo",
        "block_height": latest.index if latest else None,
        "total_blocks": len(chain),
        "total_transactions": len(all_transactions()),
        "validators_count": 0,
        "chain_valid": chain.is_valid(),
        "asset": "WRC-DEMO",
        "asset_value": "0",
        "available": True,
        "message": "Educational local blockchain. No public nodes connected.",
    }


# --------------------------------------------------
# STARTUP
# --------------------------------------------------

@app.on_event("startup")
async def startup_event():
    logger.info("%s API starting", APP_NAME)
    logger.info("Chain ID: %s", CHAIN_ID)
    logger.info("Educational chain initialized.")
    logger.info("Chain valid: %s", chain.is_valid())


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("%s API shutting down", APP_NAME)
