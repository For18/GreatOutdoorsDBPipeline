import pandas as pd
import sqlite3 as sql
import util_funcs as util
from loguru import logger

logger.add("logs/DWH_loading.log")

SDM_CONN = sql.connect("db/SDM.db")
DWH_CONN = sql.connect("db/DWH.db")

def transferCustomerHeadquarters():
    pass

def transferSalesDemographic():
    pass
    
def transferCustomerStore():
    pass

def transferCustomerContact():
    pass

def transferSalesOffice():
    pass

def transferTraining():
    pass

def transferSalesTarget():
    pass

def transferProduct():
    pass

def transferSalesRepresentative():
    pass

def transferSatisfaction():
    pass

def transferOrder():
    pass

def transferProductForecast():
    pass

def transferInventoryLevel():
    pass

def transferCustomer():
    pass

def transferOrderDetails():
    pass

def main():
    logger.info("Starting DWH transfer")

    transferCustomerHeadquarters()
    transferSalesDemographic()
    transferCustomerStore()
    transferCustomerContact()
    transferSalesOffice()
    transferTraining()
    transferSalesTarget()
    transferProduct()
    transferSalesRepresentative()
    transferSatisfaction()
    transferOrder()
    transferProductForecast()
    transferInventoryLevel()
    transferCustomer()
    transferOrderDetails()

    logger.info("Finished DWH transfer")


if __name__ == "__main__":
    main()