import sqlite3 as sql
import pandas as pd
from loguru import logger
from datetime import datetime
import math
import traceback

# TODO: actually make it log to a dedicated log target
def log(target, type, message):
   pass

def stringify_value_for_sql_query(value: any) -> str:
    if type(value) is int or type(value) is float:
        if math.isnan(value): return stringify_value_for_sql_query(None)
        return str(value)
    elif type(value) is str:
        return f"'{value.replace("'", "''")}'"
    elif value is None:
        return "NULL"
    else:
        raise TypeError(f"Unsupported type {type(value)} given for stringification")

def insert_data(data: pd.DataFrame, destination: tuple[sql.Connection, str], columns: list[str] = None):
    if data.shape[0] == 0: return
    query = f"INSERT INTO '{destination[1]}'{f" ({",".join(columns)})" if columns is not None else ""} VALUES "

    for row in data.itertuples():
        query += "("
        row = row[1:]
        for value in row:
            query += stringify_value_for_sql_query(value) + ","
        query = query[:-1] + "),"
    query = query[:-1] + ";"

    try:
        destination[0].execute(query)
        destination[0].commit()
    except:
        logger.error(f"Failed to insert into table {destination[1]}, query used: {query}\nError: {traceback.format_exc()}")

def insert_table(source: tuple[sql.Connection, str], destination: tuple[sql.Connection, str]):
    data = pd.read_sql(f"SELECT * FROM {source[1]};", source[0])
    insert_data(data=data, destination=destination, columns=data.columns)

def convert_date(date: str) -> str:
    dt = datetime.strptime(date, "%d-%b-%Y %I:%M:%S %p")
    return dt.strftime("%Y-%m-%d")
