import logging

from django.db import OperationalError, connection
from django.db.migrations.executor import MigrationExecutor

logger = logging.getLogger(__name__)


def is_database_up() -> bool:
    """Sprawdza, czy da się połączyć z bazą. Powód niepowodzenia zapisuje w logu."""
    try:
        connection.ensure_connection()
    except OperationalError as error:
        logger.error("Baza danych nie odpowiada: %s", error)
        return False
    return True


def is_schema_ready() -> bool:
    """Sprawdza, czy baza ma wszystkie migracje, tak samo jak robi to komenda migrate."""
    executor = MigrationExecutor(connection)
    return not executor.migration_plan(executor.loader.graph.leaf_nodes())
