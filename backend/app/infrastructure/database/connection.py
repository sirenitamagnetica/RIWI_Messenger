from contextlib import contextmanager
from typing import Iterator, Optional

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.config import settings

pool = ConnectionPool(
    conninfo=settings.database_url,
    min_size=1,
    max_size=10,
    kwargs={"row_factory": dict_row, "autocommit": False},
    open=False,
)


def open_pool() -> None:
    pool.open(wait=True)


def close_pool() -> None:
    pool.close()


@contextmanager
def db_transaction(actor_id: Optional[str]) -> Iterator["psycopg.Cursor"]:
    """Abre una transacción y fija el actor para RLS/funciones vía
    set_config (parametrizado, sin concatenar SQL). Si el bloque termina con
    una excepción, psycopg hace ROLLBACK automático al salir del `with`;
    si termina bien, hace COMMIT. Nunca quedan efectos parciales."""
    with pool.connection() as conn:
        with conn.cursor() as cur:
            if actor_id is not None:
                cur.execute("SELECT set_config('app.current_user_id', %s, true)", (actor_id,))
            yield cur
