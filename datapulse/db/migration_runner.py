from pathlib import Path

from datapulse.db.connection import get_db_connection

MIGRATIONS_DIRECTORY = Path(__file__).resolve().parents[2] / "database" / "migrations"

MIGRATION_LOCK_ID = 72419031


def run_migrations():
    """Apply pending database migrations in filename order."""

    connection = get_db_connection()
    applied_migrations = []

    try:
        with connection.cursor() as cursor:
            # Prevent concurrent migration runners.
            cursor.execute(
                "SELECT pg_advisory_xact_lock(%s);",
                (MIGRATION_LOCK_ID,),
            )

            # Create migration tracking table.
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version VARCHAR(255) PRIMARY KEY,
                    applied_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

            migration_files = sorted(MIGRATIONS_DIRECTORY.glob("*.sql"))

            for migration_file in migration_files:
                version = migration_file.stem

                cursor.execute(
                    """
                    SELECT 1
                    FROM schema_migrations
                    WHERE version = %s;
                    """,
                    (version,),
                )

                if cursor.fetchone():
                    continue

                migration_sql = migration_file.read_text(encoding="utf-8")

                cursor.execute(migration_sql)

                cursor.execute(
                    """
                    INSERT INTO schema_migrations (version)
                    VALUES (%s);
                    """,
                    (version,),
                )

                applied_migrations.append(version)

        connection.commit()

        for version in applied_migrations:
            print(f"Applied migration: {version}")

        if not applied_migrations:
            print("No pending migrations.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    run_migrations()
