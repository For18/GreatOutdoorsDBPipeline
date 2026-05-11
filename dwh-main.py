import pandas as pd
import sqlite3 as sql
import util_funcs as util
from loguru import logger

logger.add("logs/DWH_loading.log")

SDM_CONN = sql.connect("db/SDM.db")
DWH_CONN = sql.connect("db/DWH.db")

def main():
    pass


if __name__ == "__main__":
    main()