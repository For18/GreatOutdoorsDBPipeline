import pandas as pd
import sqlite3 as sql
import util_funcs as util
from loguru import logger
    
logger.add("logs/SDM_loading.log")

base_relative_path = "Exercise_Content/GreatOutdoors/"
source_connections: dict[str, sql.Connection] = {
    "crm": sql.connect(base_relative_path + "CRM-data.sqlite"),
    "sales": sql.connect(base_relative_path + "GO_SALES-data.sqlite"),
    "staff": sql.connect(base_relative_path + "GO_STAFF-data.sqlite")
}
sdm_conn = sql.connect("Databases/SDM.db")

def main():
    dbTables: dict[str, pd.Series[str]] = dict()
    for dbName in source_connections.keys():
        dbTables[dbName] = pd.read_sql(f"SELECT name FROM sqlite_schema WHERE type = 'table' AND name = '{dbName}'", source_connections[dbName])["name"]

    for dbName in source_connections.keys():
        tables = dbTables[dbName]
        for table in tables:
            print(dbName, table)

if __name__ == "__main__":
    main()