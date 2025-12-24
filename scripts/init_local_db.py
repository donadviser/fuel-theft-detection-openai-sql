# app/init_local_db.py

from app.sql.executor import initialise_database


initialise_database()
print("Local DuckDB Initialised")