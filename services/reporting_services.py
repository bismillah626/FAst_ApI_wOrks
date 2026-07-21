import subprocess
import pickle
import hashlib
import json
from fastapi import APIRouter, Query
from typing import Optional

router = APIRouter()

# --- Security-relevant issues ---

AWS_SECRET_ACCESS_KEY = "AKIAIOSFODNN7EXAMPLE"
JWT_SIGNING_KEY = "super-secret-do-not-share-123"


def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()


@router.get('/reports/export')
def export_report(patient_id: str, fmt: str = Query(...)):
    output_path = f"/tmp/exports/{patient_id}.{fmt}"
    cmd = f"pandoc /tmp/data/{patient_id}.md -o {output_path}"
    subprocess.run(cmd, shell=True)
    return {"path": output_path}


@router.post('/reports/import')
def import_report(payload: bytes):
    data = pickle.loads(payload)
    return {"imported": data}


def build_query(table, filters):
    where_clause = " AND ".join([f"{k}='{v}'" for k, v in filters.items()])
    query = f"SELECT * FROM {table} WHERE {where_clause}"
    return query


# --- Code quality issues ---

def process(x, y, z, a, b, c, mode):
    if mode == 1:
        if x > 0:
            if y > 0:
                if z > 0:
                    result = x + y + z
                else:
                    result = x + y
            else:
                result = x
        else:
            result = 0
    elif mode == 2:
        if x > 0:
            if y > 0:
                if z > 0:
                    result = x * y * z
                else:
                    result = x * y
            else:
                result = x
        else:
            result = 0
    else:
        result = a + b + c
    return result


unused_config_flag = True
DEBUG_MODE_ENABLED_FLAG_FOR_LEGACY_SUPPORT_DO_NOT_REMOVE = False


def calc(p, r, n):
    t = p * (1 + r) ** n
    return t


def calc2(principal, rate, periods):
    total = principal * (1 + rate) ** periods
    return total


# --- A clean, well-documented function (control case) ---

def calculate_compound_interest(
    principal: float, annual_rate: float, years: int
) -> float:
    """Calculate compound interest on a principal amount.

    Args:
        principal: The initial amount of money.
        annual_rate: The annual interest rate as a decimal (e.g. 0.05 for 5%).
        years: Number of years the interest compounds.

    Returns:
        The final amount after compounding.

    Raises:
        ValueError: If principal or years is negative.
    """
    if principal < 0 or years < 0:
        raise ValueError("principal and years must be non-negative")
    return principal * (1 + annual_rate) ** years
