import pandas as pd
import sqlite3 as sql
import util_funcs as util
from loguru import logger

logger.add("logs/DWH_loading.log")

SDM_CONN = sql.connect("db/SDM.db")
DWH_CONN = sql.connect("db/DWH.db")

def transferCustomerHeadquarters():
    logger.info("Transferring CustomerHeadquarters")
    
    customer_headquarters = pd.read_sql("SELECT * FROM customer_headquarters;", SDM_CONN)
    customer_segment = pd.read_sql("SELECT * FROM customer_segment;", SDM_CONN)
    customer_headquarters_dwh = pd.merge(customer_headquarters, customer_segment, left_on="CUSTOMER_CODEMR", right_on="SEGMENT_CODE", how="left")
    customer_headquarters_dwh.to_sql("CustomerHeadquarters", DWH_CONN, if_exists="replace", index=False)

def transferSalesDemographic():
    logger.info("Transferring SalesDemographic")

    sales_demographic = pd.read_sql("SELECT * FROM sales_demographic", SDM_CONN)
    age_group = pd.read_sql("SELECT * FROM age_group;", SDM_CONN)
    
    data = pd.merge(sales_demographic, age_group, how="left", on="AGE_GROUP_CODE")
    data = data.drop("AGE_GROUP_CODE", axis=1)
    data = data.rename(columns=(lambda c: c.lower()))

    DWH_CONN.execute("DELETE FROM SalesDemographic;")
    util.insert_data(data, destination=(DWH_CONN, "SalesDemographic"), columns=data.columns)
    
def transferCustomerStore():
    pass

def transferCustomerContact():
    logger.info("Transferring CustomerContact")

    customer_contact = pd.read_sql("SELECT * FROM customer_contact;", SDM_CONN)

    DWH_CONN.execute("DELETE FROM CustomerContact;")
    util.insert_data(customer_contact, destination=(DWH_CONN, "CustomerContact")) # Columns are in same order

def transferSalesOffice():
    logger.info("Transferring SalesOffice")

    sales_office = pd.read_sql("SELECT * FROM sales_office;", SDM_CONN)
    sales_branch = pd.read_sql("SELECT * FROM sales_branch;", SDM_CONN)

    sales_office_dwh = pd.DataFrame()
    sales_office_dwh["sales_office_code"] = [*sales_office["SALES_OFFICE_CODE"], *sales_branch["SALES_BRANCH_CODE"]]
    sales_office_dwh["address"] = [*sales_office["STREET"], *sales_branch["ADDRESS1"]]
    sales_office_dwh["address_addition"] = [*sales_office["ADDITION"], *sales_branch["ADDRESS2"]]
    sales_office_dwh["city"] = [*sales_office["CITY"], *sales_branch["CITY"]]
    sales_office_dwh["region"] = [*sales_office["REGION"], *sales_branch["REGION"]]
    sales_office_dwh["postal_zone"] = [*sales_office["ZIPCODE"], *sales_branch["POSTAL_ZONE"]]
    sales_office_dwh["country_code"] = [*sales_office["COUNTRY_CODE"], *sales_branch["COUNTRY_CODE"]]
    sales_office_dwh.to_sql("SalesOffice", DWH_CONN, if_exists="replace", index=False)

def transferTraining():
    logger.info("Transferring Training")

    training = pd.read_sql("SELECT * FROM training;", SDM_CONN)
    course = pd.read_sql("SELECT * FROM course;", SDM_CONN)
    
    training_dwh = pd.merge(training, course, how="left", left_on="COURSE_CODE", right_on="COURSE_CODE")

    DWH_CONN.execute("DELETE FROM Training;")
    util.insert_data(training_dwh, destination=(DWH_CONN, "Training"))

def transferSalesTarget():
    logger.info("Transferring SalesTarget")

    sales_target =  pd.read_sql("SELECT * FROM sales_target;", SDM_CONN)
    sales_target.rename(columns={
        'SALES_STAFF_CODE': 'sales_reprasentitive_code',
        'SALES_YEAR': 'year',
        'SALES_PERIOD': 'month',
        'RETAILER_NAME': 'customer_name',
        'SALES_TARGET': 'sales_target',
        'RETAILER_CODE': 'customer_code',
        'PRODUCT_NUMBER': 'product_code',
        }
        , inplace=True)
    sales_target.to_sql("SalesTarget", DWH_CONN, if_exists="replace", index=False)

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