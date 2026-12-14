from datetime import date

from sqlalchemy import create_engine
import os
import pandas as pd
from psycopg import sql

# Prefer a dedicated read-only database account. DATABASE_URL is recommended.
engine = create_engine(
    os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://postgres:shobanabr@localhost:5432/expense_tracker",
    )
)

def execute_query(query, params=None):
    if not isinstance(query, str):  # convert psycopg sql objects to text
        query = query.as_string()
    with engine.begin() as conn:  # commits on success, rolls back on error
        return pd.read_sql(query, conn, params=params)


def get_tables(schema_name, table_name=None):
    """
    Without table_name: return the list of tables in the schema.
    With table_name: check it exists and return its quoted identifier.
    """
    query = """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = %s
          AND table_type = 'BASE TABLE'
    """
    tables = execute_query(query, (schema_name,))["table_name"].tolist()

    if table_name is None:
        return tables
    if table_name not in tables:
        raise ValueError(f"Unknown table: {table_name}")
    return sql.Identifier(schema_name, table_name)

def get_latest_transactions(schema_name, limit=10):
    """Return the latest transactions across all tables in the schema."""
    tables = get_tables(schema_name)
    if not tables:
        return pd.DataFrame()

    results = get_expenses(schema_name, tables, limit=limit)

    # Label each row with its table, since ids can repeat across tables
    df = pd.concat([d.assign(table=name) for name, d in results.items()])
    return df.sort_values("txn_date", ascending=False).head(limit)
 
def get_expense_by_id(schema_name, table_name, id):
    """Return one expense as a dict, or None if the id doesn't exist."""
    query = sql.SQL("SELECT * FROM {} WHERE id = %s").format(
        get_tables(schema_name, table_name))
    df = execute_query(query, (id,))
    return None if df.empty else df.to_dict(orient="records")[0]

def get_expenses(schema_name, table_names, limit=10, start_date=None, end_date=None, expense_type=None, sort_by="txn_date"):
    allowed = get_tables(schema_name)
    if sort_by not in ("txn_date", "amount"):
        raise ValueError(f"Cannot sort by {sort_by}")

    conditions = []
    if expense_type:
        conditions.append(sql.SQL("lower(expense_type) = {}").format(
            sql.Literal(expense_type.lower())))
    if start_date:
        conditions.append(sql.SQL("txn_date >= {}").format(sql.Literal(start_date)))
    if end_date:  # exclusive: the day after the period ends
        conditions.append(sql.SQL("txn_date < {}").format(sql.Literal(end_date)))

    where = sql.SQL("")
    if conditions:
        where = sql.SQL("WHERE ") + sql.SQL(" AND ").join(conditions)

    results = {}
    for table in table_names:
        if table not in allowed:
            raise ValueError(f"Unknown table: {table}")
        query = sql.SQL("SELECT * FROM {} {} ORDER BY {} DESC LIMIT {}").format(
            sql.Identifier(schema_name, table), where,
            sql.Identifier(sort_by), sql.Literal(int(limit)),
        ).as_string()
        results[table] = execute_query(query)
    return results

def add_expense(schema_name, table_name, txn_date, amount, expense_type,
                description, source=None, category=None):
    required = {"table_name": table_name, "amount": amount,
                "expense_type": expense_type, "description": description,
                "source": source, "category": category}
    missing = [name for name, value in required.items() if value in (None, "")]
    if missing:
        return f"Not saved. Ask the user for: {', '.join(missing)}"
    txn_date = txn_date or date.today().isoformat()  # default to today
    if table_name not in get_tables(schema_name):
        raise ValueError(f"Unknown table: {table_name}")
    if amount <= 0:
        raise ValueError("Amount must be positive")

    query = sql.SQL(
        "INSERT INTO {} (txn_date, amount, expense_type, description, source, category, created_at) "
        "VALUES (%s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)"
    ).format(sql.Identifier(schema_name, table_name)).as_string()

    with engine.begin() as conn:  # commits on success
        conn.exec_driver_sql(query, (txn_date, amount, expense_type,
                                     description, source, category))
    return f"Added {expense_type} of {amount} on {txn_date} to {table_name}"

def update_expense(schema_name, table_name, id, txn_date=None, amount=None,
                   expense_type=None, description=None, source=None, category=None):
    """Update only the fields provided for the expense with this id."""
    values = {"txn_date": txn_date, "amount": amount, "expense_type": expense_type,
              "description": description, "source": source, "category": category}
    changes = {k: v for k, v in values.items() if v not in (None, "")}

    if not changes:
        return "Nothing updated. Ask the user what to change."
    if "amount" in changes and changes["amount"] <= 0:
        raise ValueError("Amount must be positive")

    # Builds: "amount" = %s, "category" = %s
    assignments = sql.SQL(", ").join(
        sql.SQL("{} = %s").format(sql.Identifier(column)) for column in changes)

    query = sql.SQL("UPDATE {} SET {} WHERE id = %s RETURNING *").format(
        get_tables(schema_name, table_name), assignments)

    df = execute_query(query, (*changes.values(), id))
    if df.empty:
        return f"No expense with id {id}"
    return f"Updated: {df.to_dict(orient='records')[0]}"


def delete_expense(schema_name, table_name, id):
    """Delete the expense with this id."""
    query = sql.SQL("DELETE FROM {} WHERE id = %s RETURNING *").format(
        get_tables(schema_name, table_name))

    df = execute_query(query, (id,))
    if df.empty:
        return f"No expense with id {id}"
    return f"Deleted: {df.to_dict(orient='records')[0]}"