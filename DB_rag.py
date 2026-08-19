from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

from utils.errors import handle_rag_errors

load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

DB_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DB_URL)


@handle_rag_errors("build_db_retriever")
def query_db(shipment_id: str) -> list[dict]:
    """Fetches structured shipment/supplier records from PostgreSQL."""
    query = text("""
        SELECT s.id, s.origin, s.destination, s.expected_arrival, s.status,
               s.cargo_type, s.priority,
               sup.name AS supplier_name, sup.total_orders, sup.delayed_orders
        FROM shipments s
        JOIN suppliers sup ON s.supplier_id = sup.id
        WHERE s.id = :shipment_id
    """)

    with engine.connect() as conn:
        rows = conn.execute(query, {"shipment_id": shipment_id}).mappings().all()

    return [dict(row) for row in rows]