# Data Entry SQL

A command-line Python utility for creating, querying, updating, and managing SQLite (`.db`) databases without writing repetitive boilerplate SQL. Built using Python's standard `sqlite3` library with zero external dependencies.

---

## Features
* **Auto-Connect or Create:** Automatically connects to an existing `.db` file in the working directory or initializes a new one.
* **Interactive Table Builder:** Guides you through naming tables, choosing data types (`INTEGER`, `TEXT`, `REAL`, or custom), and applying constraints (`PRIMARY KEY`, `NOT NULL`, or custom) with a live table blueprint preview.
* **Safe Row Updates & Deletions:** Previews matching rows from `WHERE` conditions and asks for confirmation before modifying or deleting data (`ALL` / `DELETE ALL` supported).
* **Schema-Aware Row Insertion:** Reads table metadata via `PRAGMA table_info()` to prompt for each column's exact data type and constraints.
* **Custom SQL Query Runner:** Supports executing multi-line SQL statements directly from the terminal with error handling.
* **CSV Automation:** Supports automically importing data into the database with a .csv file.

---

## Menu Options
1. **See tables** — List all tables in the current database.
2. **Create new table** — Build a new table interactively with a live column preview.
3. **Drop table** — Delete a table with a confirmation prompt.
4. **Query table** — View the data in a table (SELECT).
5. **Update column information** — Update specific rows using a `WHERE` match (or `ALL` rows) with a before-change preview.
6. **Insert row to table** — Insert new records guided by column types and constraints.
7. **Delete row of table** — Remove specific rows by column match (or `DELETE ALL`) after previewing matches.
8. **Run custom SQL** - Run custom SQL queries against the database.
9. **CSV Automation** - Automatically imports data from .csv file into a table.

---

## Getting Started

### Prerequisites
* **Python 3.x** (Uses only built-in `sqlite3` and `csv` modules-no `pip install` required)

### How to Run
1. Clone or download this repository.
2. Place any existing `.db` file in the same folder (or let the script create a new one).
3. Run the script:
   ```bash
   python data_entry_sql.py
   ```
