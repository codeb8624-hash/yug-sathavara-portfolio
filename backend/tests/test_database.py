"""Database configuration and live XAMPP MySQL connectivity tests."""

from __future__ import annotations

import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError

import app.models as _models  # noqa: F401 - register ORM metadata
from app.core.config import Settings
from app.core.database import Base, Database, _build_connect_args

MYSQL_ADMIN_URL = "mysql+pymysql://root:@127.0.0.1:3307/mysql"
MYSQL_TEST_DATABASE = "portfolio_db_test"
MYSQL_TEST_URL = (
    f"mysql+pymysql://root:@127.0.0.1:3307/{MYSQL_TEST_DATABASE}"
)
EXPECTED_TABLES = {
    "projects",
    "inquiries",
    "users",
    "audit_logs",
    "project_views",
}


def _xampp_mysql_reachable() -> bool:
    engine = create_engine(
        MYSQL_ADMIN_URL,
        connect_args={"connect_timeout": 2},
    )
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except SQLAlchemyError:
        return False
    finally:
        engine.dispose()


MYSQL_AVAILABLE = _xampp_mysql_reachable()


def test_default_database_url_targets_xampp_mysql_on_port_3307():
    default_url = Settings.model_fields["database_url"].default
    url = make_url(default_url)

    assert url.drivername == "mysql+pymysql"
    assert url.username == "root"
    assert url.password in {None, ""}
    assert url.host == "127.0.0.1"
    assert url.port == 3307
    assert url.database == "portfolio_db"


def test_mysql_engine_enables_pre_ping_and_connection_recycling():
    database = Database(MYSQL_TEST_URL)
    try:
        pool = database.engine.pool
        assert pool._pre_ping is True
        assert pool._recycle == 1800

        connect_args = _build_connect_args(MYSQL_TEST_URL)
        assert connect_args["connect_timeout"] == 5
        assert connect_args["charset"] == "utf8mb4"
    finally:
        database.dispose()


@pytest.mark.skipif(
    not MYSQL_AVAILABLE,
    reason="XAMPP MySQL is not reachable on 127.0.0.1:3307",
)
def test_live_xampp_mysql_connection_and_table_creation():
    admin_engine = create_engine(
        MYSQL_ADMIN_URL,
        connect_args={"connect_timeout": 5},
    )
    test_engine = create_engine(
        MYSQL_TEST_URL,
        pool_pre_ping=True,
        pool_recycle=1800,
        connect_args={"connect_timeout": 5, "charset": "utf8mb4"},
    )

    try:
        with admin_engine.begin() as connection:
            connection.execute(
                text(
                    "CREATE DATABASE IF NOT EXISTS "
                    f"{MYSQL_TEST_DATABASE} "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
            )

        Base.metadata.create_all(test_engine)

        tables = set(inspect(test_engine).get_table_names())
        assert EXPECTED_TABLES <= tables

        with test_engine.connect() as connection:
            assert connection.execute(text("SELECT 1")).scalar_one() == 1
            assert (
                connection.execute(text("SELECT DATABASE()")).scalar_one()
                == MYSQL_TEST_DATABASE
            )
    finally:
        try:
            Base.metadata.drop_all(test_engine)
        finally:
            test_engine.dispose()
            with admin_engine.begin() as connection:
                connection.execute(
                    text(f"DROP DATABASE IF EXISTS {MYSQL_TEST_DATABASE}")
                )
            admin_engine.dispose()
