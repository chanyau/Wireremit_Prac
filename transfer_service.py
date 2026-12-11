from decimal import Decimal

from database import db_cursor
from fee import calculate_fee, CENT

VALID_STATUSES = {"PENDING", "PAID", "FAILED", "CANCELLED"}


class ValidationError(Exception): ...
class NotFoundError(Exception): ...
class ConflictError(Exception): ...


def create_transfer(customer_id, recipient_id, amount):
    try:
        fee = calculate_fee(amount)  # single source of truth for the 10-1,000 range
    except ValueError as e:
        raise ValidationError(str(e))

    amount = Decimal(str(amount))
    if amount != amount.quantize(CENT):
        raise ValidationError("amount can have at most 2 decimal places")

    with db_cursor() as cur:
        cur.execute("SELECT 1 FROM customers WHERE id=%s", (customer_id,))
        if not cur.fetchone():
            raise ValidationError("customer does not exist")
        cur.execute("SELECT 1 FROM recipients WHERE id=%s AND customer_id=%s",
                    (recipient_id, customer_id))
        if not cur.fetchone():
            raise ValidationError("recipient does not exist or does not belong to this customer")
        cur.execute(
            """INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status)
               VALUES (%s, %s, %s, %s, %s, 'PENDING') RETURNING *""",
            (customer_id, recipient_id, amount, fee, amount + fee),
        )
        return cur.fetchone()


def get_transfer(transfer_id):
    with db_cursor() as cur:
        cur.execute("SELECT * FROM transfers WHERE id=%s", (transfer_id,))
        row = cur.fetchone()
    if not row:
        raise NotFoundError("transfer not found")
    return row


def cancel_transfer(transfer_id):
    with db_cursor() as cur:
        # one atomic statement: no gap between checking status and updating it
        cur.execute("""UPDATE transfers SET status='CANCELLED'
                       WHERE id=%s AND status='PENDING' RETURNING *""", (transfer_id,))
        row = cur.fetchone()
        if row:
            return row
        cur.execute("SELECT 1 FROM transfers WHERE id=%s", (transfer_id,))
        exists = cur.fetchone()
    if not exists:
        raise NotFoundError("transfer not found")
    raise ConflictError("only PENDING transfers can be cancelled")


def list_transfers(customer_id, status=None):
    if status is not None:
        status = status.upper()
        if status not in VALID_STATUSES:
            raise ValidationError(f"status must be one of {sorted(VALID_STATUSES)}")

    with db_cursor() as cur:
        cur.execute("SELECT 1 FROM customers WHERE id=%s", (customer_id,))
        if not cur.fetchone():
            raise NotFoundError("customer not found")
        sql, params = "SELECT * FROM transfers WHERE customer_id=%s", [customer_id]
        if status:
            sql += " AND status=%s"
            params.append(status)
        cur.execute(sql + " ORDER BY created_at DESC, id DESC", params)
        return cur.fetchall()