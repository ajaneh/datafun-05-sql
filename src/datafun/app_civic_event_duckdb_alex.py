# === DECLARE IMPORTS ===

import logging
from pathlib import Path
from typing import Final

# External (must be listed in pyproject.toml)
from datafun_toolkit.logger import get_logger, log_header
import duckdb

# === CONFIGURE LOGGER ONCE PER MODULE (FILE) ===

LOG: logging.Logger = get_logger("P05", level="DEBUG")

# === DECLARE GLOBAL CONSTANTS ===

ROOT_DIR: Final[Path] = Path.cwd()

DATA_RAW_DIR: Final[Path] = ROOT_DIR / "data" / "raw" / "civic_event_alex"
DATA_PROCESSED_DIR: Final[Path] = ROOT_DIR / "data" / "processed" / "civic_event_alex"
ARTIFACTS_DIR: Final[Path] = ROOT_DIR / "artifacts" / "duckdb"
SQL_DIR: Final[Path] = ROOT_DIR / "sql" / "duckdb"

CIVIC_EVENT_CSV: Final[Path] = DATA_RAW_DIR / "alex_civic_event.csv"
ATTENDANCE_CSV: Final[Path] = DATA_RAW_DIR / "alex_attendance.csv"
DB_PATH: Final[Path] = ARTIFACTS_DIR / "alex_civic_event.duckdb"

# === DECLARE HELPER FUNCTION:  READ SQL FROM PATH ===


def read_sql(sql_path: Path) -> str:
    """Read a SQL file from disk.

    Every pathlib Path object has a built-in read_text() method.
    We tell it to use UTF-8 encoding so that it works on all platforms.

    Args:
        sql_path (Path): Path to the SQL file.

    Returns:
        str: The contents of the SQL file as a string.
    """
    return sql_path.read_text(encoding="utf-8")


# === DECLARE HELPER FUNCTION:  RUN SQL ACTION (NO RESULTS) ===


def run_sql_script(con: duckdb.DuckDBPyConnection, sql_path: Path) -> None:
    """Execute a SQL action script file (DDL, COPY, or cleanup).

    DuckDB can run multiple SQL statements in a single execute() call.

    Args:
        con (duckdb.DuckDBPyConnection): DuckDB connection object.
        sql_path (Path): Path to the SQL file to be executed.

    Returns:
        None
    """
    LOG.info(f"RUN SQL script: {sql_path}")
    sql_text = read_sql(sql_path)
    con.execute(sql_text)
    LOG.info(f"DONE SQL script: {sql_path}")


# === DECLARE HELPER FUNCTION:  RUN SQL QUERY (LOG AND SAVE RESULTS) ===


def run_sql_query_and_export(
    con: duckdb.DuckDBPyConnection,
    sql_path: Path,
    csv_path: Path,
) -> None:
    """Run a query, log its results, and export the rows to CSV."""
    LOG.info("")
    LOG.info(f"RUN SQL query and export: {sql_path}")
    sql_text = read_sql(sql_path)
    query_text = sql_text

    result = con.execute(query_text)
    rows = result.fetchall()
    columns = [col[0] for col in result.description]

    LOG.info("====================================")
    LOG.info(sql_path.name)
    LOG.info("====================================")
    LOG.info(", ".join(columns))

    for row in rows:
        LOG.info(", ".join(str(value) for value in row))

    # DuckDB's COPY expects a single statement without a semicolon
    query_text = sql_text.strip()
    if query_text.endswith(";"):
        query_text = query_text[:-1]

    LOG.info(f"EXPORT CSV: {csv_path}")
    con.execute(
        f"""
        COPY ({query_text})
        TO '{csv_path.as_posix()}'
        (HEADER, DELIMITER ',', QUOTE '"');
        """
    )
    LOG.info(f"DONE EXPORT CSV: {csv_path}")


# === DEFINE THE MAIN FUNCTION ===


def main() -> None:
    """Run the pipeline."""
    log_header(LOG, "P05 Civic Event Pipeline (DuckDB)")

    LOG.info("START main()")
    LOG.info(f"ROOT_DIR: {ROOT_DIR}")
    LOG.info(f"DATA_RAW_DIR: {DATA_RAW_DIR}")
    LOG.info(f"DATA_PROCESSED_DIR: {DATA_PROCESSED_DIR}")
    LOG.info(f"SQL_DIR: {SQL_DIR}")
    LOG.info(f"DB_PATH: {DB_PATH}")

    # Make sure the artifacts directory exists
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    # Open a DuckDB connection
    con = duckdb.connect(str(DB_PATH))

    try:
        # ----------------------------------------------------
        # STEP 1: CLEAN (optional, common practice during development)
        # ----------------------------------------------------
        run_sql_script(con, SQL_DIR / "alex_civic_event_clean.sql")

        # ----------------------------------------------------
        # STEP 2: BOOTSTRAP (create tables, load CSV data)
        # ----------------------------------------------------
        run_sql_script(con, SQL_DIR / "alex_civic_event_bootstrap.sql")

        # ----------------------------------------------------
        # STEP 3: RUN BASIC QUERIES
        # ----------------------------------------------------
        LOG.info("\n========================\n")
        LOG.info("\nHow Does Attendee Type Correlate With Contributions?")
        run_sql_query_and_export(
            con,
            SQL_DIR / "alex_civic_event_query_contribution_by_attendee.sql",
            ARTIFACTS_DIR / "alex_contribution_by_attendee.csv",
        )
        LOG.info("\n========================\n")
        # More complex query
        run_sql_query_and_export(
            con,
            SQL_DIR / "alex_civic_event_query_contribution_by_event.sql",
            ARTIFACTS_DIR / "alex_contribution_by_event.csv",
        )
        LOG.info("\n========================\n")
        run_sql_query_and_export(
            con,
            SQL_DIR / "alex_civic_event_query_count_checked_in.sql",
            ARTIFACTS_DIR / "alex_count_checked_in.csv",
        )
        LOG.info("\n========================\n")
        LOG.info("========================")
        LOG.info("Executed successfully!")
        LOG.info("========================")

    finally:
        # Regardless of success or failure, always close the connection
        con.close()

    LOG.info("END main()")


# === CONDITIONAL EXECUTION GUARD ===

if __name__ == "__main__":
    main()
