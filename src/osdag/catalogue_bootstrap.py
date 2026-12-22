"""Build Osdag's bundled catalogue without invoking a platform SQLite CLI."""
from contextlib import closing
from importlib.resources import files
import os
from pathlib import Path
import sqlite3
from tempfile import NamedTemporaryFile


_REQUIRED_TABLES = (
    "Bolt", "Anchor_Bolt", "Material", "Beams", "Columns",
    "Angles", "Channels", "CHS", "SHS", "RHS",
)


def _validate(connection):
    if connection.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
        raise ValueError("SQLite integrity check failed.")
    for table in _REQUIRED_TABLES:
        if connection.execute(f'SELECT 1 FROM "{table}" LIMIT 1').fetchone() is None:
            raise ValueError(f"Catalogue table {table} is empty.")


def ensure_catalogue(sql_path, db_path):
    """Use an existing valid catalogue or atomically build a missing/zero-byte one.

    Never replace a nonempty catalogue because a bundled SQL timestamp changed.
    Nonempty invalid data is left untouched for inspection/backup.
    """
    sql_path, db_path = Path(sql_path), Path(db_path)
    temp_path = None
    try:
        if db_path.exists() and db_path.stat().st_size:
            with closing(sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)) as connection:
                _validate(connection)
            return db_path
        if db_path.is_symlink():
            raise ValueError("Refusing to replace a zero-byte database symlink.")

        sql = sql_path.read_text(encoding="utf-8")
        with NamedTemporaryFile(dir=db_path.parent, suffix=".sqlite", delete=False) as handle:
            temp_path = Path(handle.name)
        with closing(sqlite3.connect(temp_path)) as connection:
            connection.executescript(sql)
            _validate(connection)
            connection.commit()

        # If another startup finished, validate its catalogue instead of replacing it.
        if db_path.exists() and db_path.stat().st_size:
            with closing(sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)) as connection:
                _validate(connection)
        else:
            os.replace(temp_path, db_path)
            temp_path = None
        return db_path
    except (sqlite3.Error, OSError, ValueError) as error:
        raise RuntimeError(
            f"Cannot initialize Osdag catalogue at {db_path}. "
            "Check write access for a first run, or back up and inspect any existing catalogue."
        ) from error
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def bundled_catalogue_path():
    resource = files("osdag.data.ResourceFiles.Database")
    return ensure_catalogue(resource.joinpath("Intg_osdag.sql"), resource.joinpath("Intg_osdag.sqlite"))
