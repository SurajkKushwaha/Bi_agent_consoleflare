import duckdb
from langchain.tools import tool

DB_PATH = r'data\warehouse.duckdb'

@tool
def list_tables() -> str:
    '''
    List the tables available in the company database.
    Use this when the data notes do not identify the table you need.

    '''
    connection = duckdb.connect(DB_PATH,read_only=True)
    try:
        tables = connection.execute("SHOW TABLES").fetchall()
    finally:
        connection.close()

    l1 = [row[0] for row in tables]
    l1 = ' '.join(l1)
    return l1

@tool
def get_schema(table_name : str) -> str:
    """
    Show the columns and three sample rows for one table.

    Use this when the data notes lack a column or value format, or when
    a query reports a schema error.
    """
    quoted_table = '"' + table_name.replace('"', '""') + '"'

    connection = duckdb.connect(DB_PATH,read_only=True)
    try:
        columns = connection.execute(f'DESCRIBE {quoted_table}').df()
        rows = connection.execute(f'SELECT * FROM {quoted_table} LIMIT 3').df()


    except duckdb.Error as exc:
        return f"Could not inspect table '{table_name}': {exc}"
    finally:
        connection.close()
    columns_text = columns[["column_name", "column_type"]].to_string(index=False)
    rows_text = rows.to_string(index=False)

    return (
        f"Table: {table_name}\n\n"
        f"Columns:\n{columns_text}\n\n"
        f"Sample rows:\n{rows_text}"
    )

@tool
def run_sql(query:str) -> str:
    '''
    Run a read-only SQL SELECT query on the company DuckDB database.

    Use exact table and column names from the data notes or get_schema.
    Submit one SELECT or WITH query at a time.
    '''
    cleaned_query = query.strip().rstrip(";").strip()
    upper_query = cleaned_query.upper()



    if not cleaned_query.startswith(('SELECT','WITH')):
        return "BLOCKD : only SELECT QUERIES ARE ALLOWED"
    if ';' in cleaned_query:
        return 'Blocked: Only one query at a time is allowed'

    blocked_words = {
        "INSERT", "UPDATE", "DELETE", "CREATE",
        "DROP", "ALTER", "ATTACH", "COPY",
    }

    for word in upper_query.split(' '):
        if word in blocked_words:
            return f'BLOCKED {word} is not allowed.Only SELECT Queries are allowed.'

    if 'LIMIT' not in cleaned_query:
        cleaned_query += ' LIMIT 100'

    connection = duckdb.connect(DB_PATH,read_only=True)

    try:
        result = connection.execute(cleaned_query).df()
    except duckdb.Error as exc:
        return f'Error : {exc}'
    finally:
        connection.close()

    if result.empty:
        return 'WARNING : the query returned no rows'

    return result.to_string(index=False)



















