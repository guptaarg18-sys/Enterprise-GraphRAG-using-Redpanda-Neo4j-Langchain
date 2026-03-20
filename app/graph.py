from __future__ import annotations

from contextlib import contextmanager
from typing import Any

from neo4j import GraphDatabase
from config.settings import settings


driver = GraphDatabase.driver(
    settings.neo4j_uri,
    auth=(settings.neo4j_user, settings.neo4j_password),
)


@contextmanager
def session(database: str | None = None):
    s = driver.session(database=database or settings.neo4j_database)
    try:
        yield s
    finally:
        s.close()


def run_query(query: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    with session() as s:
        result = s.run(query, params or {})
        return [record.data() for record in result]


def run_write(query: str, params: dict[str, Any] | None = None) -> None:
    with session() as s:
        s.execute_write(lambda tx: tx.run(query, params or {}).consume())


def run_scalar(query: str, params: dict[str, Any] | None = None, key: str = "value") -> Any:
    rows = run_query(query, params)
    return rows[0].get(key) if rows else None


def close_driver() -> None:
    driver.close()
