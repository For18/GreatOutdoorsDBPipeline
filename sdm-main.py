import pandas as pd
import sqlite3 as sql
import util_funcs as util
from loguru import logger
    
logger.add("logs/SDM_loading.log")

base_relative_path = "Exercise_Content/"
source_connections: dict[str, sql.Connection] = {
    "crm": sql.connect(base_relative_path + "CRM-data.sqlite"),
    "sales": sql.connect(base_relative_path + "GO_SALES-data.sqlite"),
    "staff": sql.connect(base_relative_path + "GO_STAFF-data.sqlite")
}

source_csv_files = {
    "Exercise_Content/INVENTORY_LEVELS-data.csv": "inventory_level",
    "Exercise_Content/PRODUCT_FORECAST-data.csv": "product_forecast",
    "Exercise_Content/SALES_TARGET-data.csv": "sales_target"
}

sdm_conn = sql.connect("db/SDM.db")

def main():
    logger.info("Starting SDM synchronisation")

    for dbName in source_connections.keys():
        source_tables = pd.read_sql(f"SELECT name FROM sqlite_schema WHERE type = 'table';", source_connections[dbName])["name"]
        source_conn = source_connections[dbName]
        for table in source_tables:
            logger.info(f"Synchronising table \"{dbName}.{table}\"")
            sdm_conn.execute(f"DELETE FROM {table};")
            util.insert_table(source=(source_conn, table), destination=(sdm_conn, table))
    
    for filePath in source_csv_files.keys():
        tableName = source_csv_files[filePath]

        logger.info(f"Synchonising csv file \"{filePath}\" to table \"{tableName}\"")
        
        data = pd.read_csv(filePath, encoding="latin-1")

        sdm_conn.execute(f"DELETE FROM {tableName};")
        util.insert_data(data, destination=(sdm_conn, tableName), columns=data.columns)
    
    logger.info("Finished SDM synchonisation")

if __name__ == "__main__":
    main()