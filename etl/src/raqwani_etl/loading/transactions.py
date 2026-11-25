from contextlib import contextmanager


@contextmanager
def transaction(connection):
    connection.begin()
    try:
        yield
        connection.commit()
    except Exception:
        connection.rollback()
        raise
