# datafun-05-sql

[![Workflow Guide](https://img.shields.io/badge/Pro--Guide-pro--analytics--02-green)](https://denisecase.github.io/pro-analytics-02/workflow-b-apply-example-project/)
[![Python 3.14](https://img.shields.io/badge/python-3.14%2B-blue?logo=python)](./pyproject.toml)
[![MIT](https://img.shields.io/badge/license-see%20LICENSE-yellow.svg)](./LICENSE)

> Professional Python project: relational data and SQL analytics.


## Command Reference

The commands below are used in the workflow guide above.
They are provided here for convenience.

Follow the guide for the **full instructions**.

<details>
<summary>Show command reference</summary>

### In a machine terminal (open in your `Repos` folder)

After you get a copy of this repo in your own GitHub account,
open a machine terminal in your `Repos` folder:

```shell
# Replace username with YOUR GitHub username.
git clone https://github.com/ajaneh/datafun-05-sql

cd datafun-05-sql
code .
```

### In a VS Code terminal

These are listed for convenience.
For best results, follow the detailed instructions in
[pro-analytics-02 guide](https://denisecase.github.io/pro-analytics-02/).

```shell
uv self update
uv python pin 3.14
uv lock --upgrade
uv sync --extra dev --extra docs --upgrade

uvx pre-commit install

git add -A
uvx pre-commit run --all-files
# repeat if changes were made
uvx pre-commit run --all-files

# run the example pipelines (duckdb and sqlite)
uv run python -m datafun.app_retail_duckdb_case
uv run python -m datafun.app_retail_sqlite_case

#Run the custom pipeline
uv run python -m datafun.app_civic_event_duckdb_alex

# do chores
uv run ruff format .
uv run ruff check . --fix
uv run python -m pyright
uv run python -m pytest
uv run python -m zensical build

# save progress
git add -A
git commit -m "update"
git push -u origin main
```

</details>

## Notes

- Use the **UP ARROW** and **DOWN ARROW** in the terminal to scroll through past commands.
- Use `CTRL+f` to find (and replace) text within a file.
- You do not need to add to or modify `tests/`. They are provided for example only.
- Many files are silent helpers. Explore as you like, but nothing is required.
- You do NOT not to understand everything; understanding builds naturally over time.

## Troubleshooting >>>

If you see something like this in your terminal: `>>>` or `...`
You accidentally started Python interactive mode.
It happens.
Press `Ctrl+c` (both keys together) or `Ctrl+Z` then `Enter` on Windows.

## My Custom Project

I created `alex_civic_event.duckdb`.

### The query I found most interesting was Contribution Per Attendee

| attendee_type | attendance_count | total_contribution | avg_contribution |
| :------------ | :--------------: | :----------------: | ---------------: |
| Vendor        |        6        |       460.0       |            76.67 |
| Member        |        8        |       275.0       |            34.38 |
| Guest         |        7        |       125.0       |            17.86 |
| Student       |        5        |        10.0        |                2 |

It's not surprising to see that members contributed more than guests or students. Attendees were only counted if they had checked in, to ensure more accurate averages.

### Pipeline
My pipeline generally followed the provided example. SQL queries were written in separate files then executed in python. I wanted to save the results of my queries so I added a "copy" feature to the run SQL query function.

```python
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
```

[SQL Files](sql\duckdb\alex_civic_event_query_contribution_by_attendee.sql)
