from decimal import Decimal

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException
from typing import Optional

import transfer_service as svc
from database import db_cursor

app = FastAPI(title="Wiremit Transfers Service")


def present(row: dict) -> dict:
    """Return money as exact 2-decimal strings (avoids float rounding)."""
    return {**row, **{k: f"{row[k]:.2f}" for k in ("amount", "fee", "total")}}


class TransferIn(BaseModel):
    customerId: int
    recipientId: int
    amount: Decimal


def error(status, message):
    return JSONResponse(status_code=status, content={"error": message})


@app.exception_handler(svc.ValidationError)
async def _validation(request: Request, exc):
    return error(400, str(exc))

@app.exception_handler(svc.NotFoundError)
async def _not_found(request: Request, exc):
    return error(404, str(exc))

@app.exception_handler(svc.ConflictError)
async def _conflict(request: Request, exc):
    return error(409, str(exc))

@app.exception_handler(StarletteHTTPException)
async def _http(request: Request, exc):
    return error(exc.status_code, exc.detail)

@app.exception_handler(RequestValidationError)  # brief wants 400, not FastAPI's 422
async def _bad_body(request: Request, exc):
    msgs = [f"{'.'.join(map(str, e['loc'][1:]))}: {e['msg']}" for e in exc.errors()]
    return error(400, "; ".join(msgs))


@app.get("/health")
def health():
    try:
        with db_cursor() as cur:
            cur.execute("SELECT 1")
        return {"status": "ok"}
    except Exception:
        raise HTTPException(503, "database unreachable")


@app.post("/transfers", status_code=201)
def create(body: TransferIn):
    return present(svc.create_transfer(body.customerId, body.recipientId, body.amount))


@app.get("/transfers/{transfer_id}")
def get(transfer_id: int):
    return present(svc.get_transfer(transfer_id))


@app.patch("/transfers/{transfer_id}/cancel")
def cancel(transfer_id: int):
    return present(svc.cancel_transfer(transfer_id))


@app.get("/customers/{customer_id}/transfers")
def customer_transfers(customer_id: int, status: Optional[str] = None):
    return [present(r) for r in svc.list_transfers(customer_id, status)]