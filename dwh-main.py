import pandas as pd
import sqlite3 as sql
import util_funcs as util
from loguru import logger
from datetime import datetime

logger.add("logs/DWH_loading.log")

SDM_CONN = sql.connect("db/SDM.db")
DWH_CONN = sql.connect("db/DWH.db")

def transferCustomerHeadquarters():
    logger.info("Transferring CustomerHeadquarters")
    
    customer_headquarters = pd.read_sql("SELECT * FROM customer_headquarters;", SDM_CONN)
    customer_segment = pd.read_sql("SELECT * FROM customer_segment;", SDM_CONN)
    customer_headquarters_dwh = pd.merge(customer_headquarters, customer_segment, on="SEGMENT_CODE", how="left")

    customer_headquarters_dwh.rename(columns={
        "CUSTOMER_CODEMR": "CUSTOMER_HQ_CODE",
        "ADDRESS1": "ADDRESS",
        "ADDRESS2": "ADDRESS_ADDITION",
    }, inplace=True)
    customer_headquarters_dwh.drop("SEGMENT_CODE", axis=1, inplace=True)

    DWH_CONN.execute("DELETE FROM CustomerHeadquarters;")
    util.insert_data(customer_headquarters_dwh, destination=(DWH_CONN, "CustomerHeadquarters"), columns=customer_headquarters_dwh.columns)

def transferSalesDemographic():
    logger.info("Transferring SalesDemographic")

    sales_demographic = pd.read_sql("SELECT * FROM sales_demographic", SDM_CONN)
    age_group = pd.read_sql("SELECT * FROM age_group;", SDM_CONN)
    
    data = pd.merge(sales_demographic, age_group, how="left", on="AGE_GROUP_CODE")
    data = data.drop("AGE_GROUP_CODE", axis=1)
    data.rename(columns={"CUSTOMER_CODEMR": "CUSTOMER_HQ_CODE"}, inplace=True)

    data = data.rename(columns=(lambda c: c.lower()))

    DWH_CONN.execute("DELETE FROM SalesDemographic;")
    util.insert_data(data, destination=(DWH_CONN, "SalesDemographic"), columns=data.columns)
    
def transferCustomerStore():
    logger.info("Transferring CustomerStore")
    current_date = datetime.today()

    customer_store = pd.read_sql("SELECT * FROM customer_store;", SDM_CONN)
    retailer_site = pd.read_sql("SELECT * FROM retailer_site;", SDM_CONN)
    crm_country = pd.read_sql("SELECT * FROM crm_country;", SDM_CONN)
    sales_territory = pd.read_sql("SELECT * FROM sales_territory;", SDM_CONN)

    customer_store.rename(columns={
        "CUSTOMER_SITE_CODE": "CUSTOMER_STORE_CODE",
        "STREET": "ADDRESS",
        "ADDITION": "ADDRESS_ADDITION"
    }, inplace=True)
    retailer_site.rename(columns={
        "RETAILER_SITE_CODE": "CUSTOMER_STORE_CODE",
        "RETAILER_CODE": "CUSTOMER_CODE",
        "ADDRESS1": "ADDRESS",
        "ADDRESS2": "ADDRESS_ADDITION",
        "REGION": "STATE",
        "POSTAL_ZONE": "ZIPCODE",
    }, inplace=True)

    data = pd.concat([customer_store, retailer_site], axis=0)
    data = data.drop_duplicates(["CUSTOMER_STORE_CODE"])
    data = pd.merge(data, crm_country, how="left", on="COUNTRY_CODE")
    data = pd.merge(data, sales_territory, how="left", on="SALES_TERRITORY_CODE")

    data = data.drop("SALES_TERRITORY_CODE", axis=1)
    data.rename(columns={"FLAG_IMAGE": "COUNTRY_FLAG_IMAGE"}, inplace=True)
    
    data.rename(columns=lambda v: v.lower(), inplace=True)

    data["customer_store_code"] = data["customer_store_code"].map(lambda v: int(v))

    current = pd.read_sql("SELECT * FROM CustomerStore;", DWH_CONN)
    inserts, updates, deletes = util.split_table_change_categories(
        data, current,
        on="customer_store_code"
    )
    for update in updates.iterrows():
        deletes.loc[len(deletes)] = update[1]
        inserts.loc[len(inserts)] = update[1]
    deleted_ids = deletes["customer_store_code"].drop_duplicates()
    if len(deleted_ids) > 0: DWH_CONN.execute(f"UPDATE CustomerStore_History SET active_to = '{current_date.strftime("%Y-%m-%d")}' WHERE active_to IS NULL AND customer_store_code IN ({",".join([str(v) for v in deleted_ids])});")
    inserts["active_from"] = current_date.strftime("%Y-%m-%d")
    inserts["active_to"] = None
    util.insert_data(inserts, destination=(DWH_CONN, "CustomerStore_History"), columns=inserts.columns)

def transferCustomerContact():
    logger.info("Transferring CustomerContact")
    current_date = datetime.today()

    customer_contact = pd.read_sql("SELECT * FROM customer_contact;", SDM_CONN)

    customer_contact.rename(columns=lambda v: v.lower(), inplace=True)
    customer_contact.rename(columns={"customer_site_code": "customer_store_code"}, inplace=True)

    customer_contact["customer_contact_code"] = customer_contact["customer_contact_code"].map(lambda v: int(v))

    current = pd.read_sql("SELECT * FROM CustomerContact;", DWH_CONN)
    inserts, updates, deletes = util.split_table_change_categories(
        customer_contact, current,
        on="customer_contact_code"
    )
    for update in updates.iterrows():
        deletes.loc[len(deletes)] = update[1]
        inserts.loc[len(inserts)] = update[1]
    deleted_ids = deletes["customer_contact_code"].drop_duplicates()
    if len(deleted_ids) > 0: DWH_CONN.execute(f"UPDATE CustomerContact_History SET active_to = '{current_date.strftime("%Y-%m-%d")}' WHERE active_to IS NULL AND customer_contact_code IN ({",".join([str(v) for v in deleted_ids])});")
    inserts["active_from"] = current_date.strftime("%Y-%m-%d")
    inserts["active_to"] = None
    util.insert_data(inserts, destination=(DWH_CONN, "CustomerContact_History"), columns=inserts.columns)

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

    sales_office_dwh.drop_duplicates(["sales_office_code"], inplace=True)    

    DWH_CONN.execute("DELETE FROM SalesOffice;")
    util.insert_data(sales_office_dwh, destination=(DWH_CONN, "SalesOffice"), columns=sales_office_dwh.columns)

def transferTraining():
    logger.info("Transferring Training")

    training = pd.read_sql("SELECT * FROM training;", SDM_CONN)
    course = pd.read_sql("SELECT * FROM course;", SDM_CONN)
    
    training_dwh = pd.merge(training, course, how="left", left_on="COURSE_CODE", right_on="COURSE_CODE")

    DWH_CONN.execute("DELETE FROM Training;")
    util.insert_data(training_dwh, destination=(DWH_CONN, "Training"), columns=training_dwh.columns)

def transferSalesTarget():
    logger.info("Transferring SalesTarget")

    sales_target =  pd.read_sql("SELECT * FROM sales_target;", SDM_CONN)
    sales_target.rename(columns={
        'SALES_STAFF_CODE': 'sales_representative_code',
        'SALES_YEAR': 'year',
        'SALES_PERIOD': 'month',
        'RETAILER_NAME': 'customer_name',
        'SALES_TARGET': 'sales_target',
        'RETAILER_CODE': 'customer_code',
        'PRODUCT_NUMBER': 'product_code',
    }, inplace=True)

    DWH_CONN.execute("DELETE FROM SalesTarget;")
    util.insert_data(sales_target, destination=(DWH_CONN, "SalesTarget"), columns=sales_target.columns)

def transferProduct():
    logger.info("Transferring Product")
    product = pd.read_sql("SELECT * FROM PRODUCT;", SDM_CONN)
    product_line = pd.read_sql("SELECT * FROM product_line;", SDM_CONN) 
    product_type = pd.read_sql("SELECT * FROM product_type;", SDM_CONN)

    product_dwh = pd.DataFrame()
    product_dwh["product_code"] = product["PRODUCT_NUMBER"]
    product_dwh["introduction_date"] = product["INTRODUCTION_DATE"].apply(util.convert_date)
    product_dwh["product_image"] = product["PRODUCT_IMAGE"]
    product_dwh["language"] = product["LANGUAGE"]
    product_dwh["description"] = product["DESCRIPTION"]
    product_dwh["product_name"] = product["PRODUCT_NAME"]
    product_dwh["product_line_en"] = product_line["PRODUCT_LINE_EN"]
    product_dwh["product_type_en"] = product_type["PRODUCT_TYPE_EN"]

    DWH_CONN.execute("DELETE FROM Product;")
    util.insert_data(product_dwh, destination=(DWH_CONN, "Product"), columns=product_dwh.columns)

def transferSalesRepresentative():
    logger.info("Transferring SalesRepresentative")
    
    staff = pd.read_sql("SELECT * FROM sales_staff;", SDM_CONN)
    representative = pd.read_sql("SELECT * FROM sales_representative;", SDM_CONN)
    
    sales_rep_dwh = pd.DataFrame()
    sales_rep_dwh["sales_representative_code"] = [*staff["SALES_STAFF_CODE"], *representative["SALES_REPRESENTATIVE_CODE"]]
    sales_rep_dwh["first_name"] = [*staff["FIRST_NAME"], *representative["FIRST_NAME"]]
    sales_rep_dwh["last_name"] = [*staff["LAST_NAME"], *representative["LAST_NAME"]]
    sales_rep_dwh["position_en"] = [*staff["POSITION_EN"], *representative["POSITION_EN"]]
    sales_rep_dwh["work_phone"] = [*staff["WORK_PHONE"], *representative["WORK_PHONE"]]
    sales_rep_dwh["extension"] = [*staff["EXTENSION"], *representative["EXTENSION"]]
    sales_rep_dwh["fax"] = [*staff["FAX"], *representative["FAX"]]
    sales_rep_dwh["email"] = [*staff["EMAIL"], *representative["EMAIL"]]
    sales_rep_dwh["date_hired"] = pd.Series([*staff["DATE_HIRED"], *representative["DATE_HIRED"]]).apply(util.convert_date)
    sales_rep_dwh["sales_office_code"] = [*staff["SALES_BRANCH_CODE"], *representative["SALES_OFFICE_CODE"]]
    sales_rep_dwh["manager_code"] = representative["MANAGER_CODE"]

    sales_rep_dwh.drop_duplicates(["sales_representative_code"], inplace=True)
    DWH_CONN.execute("DELETE FROM SalesRepresentative;")
    util.insert_data(sales_rep_dwh, destination=(DWH_CONN, "SalesRepresentative"), columns=sales_rep_dwh.columns)

def transferSatisfaction():
    logger.info("Transferring Satisfaction")

    satisfaction = pd.read_sql("SELECT * FROM satisfaction;", SDM_CONN)
    satisfaction_type = pd.read_sql("SELECT * FROM satisfaction_type;", SDM_CONN)

    satisfaction_dwh = pd.merge(satisfaction, satisfaction_type, how="left", on="SATISFACTION_TYPE_CODE")
    satisfaction_dwh.drop("SATISFACTION_TYPE_CODE", axis=1, inplace=True)

    satisfaction_dwh = satisfaction_dwh.rename(columns=(lambda c: c.lower()))
    
    DWH_CONN.execute("DELETE FROM Satisfaction;")
    util.insert_data(satisfaction_dwh, destination=(DWH_CONN, "Satisfaction"), columns=satisfaction_dwh.columns)

def transferOrder():
    logger.info("Transferring Order")
    order_header = pd.read_sql("SELECT * FROM order_header;", SDM_CONN)
    order_method = pd.read_sql("SELECT * FROM order_method;", SDM_CONN)
    
    order_dwh = pd.DataFrame()
    order_dwh["order_code"] = order_header["ORDER_NUMBER"]
    order_dwh["customer_store_code"] = order_header["RETAILER_SITE_CODE"]
    order_dwh["sales_representative_code"] = order_header["SALES_STAFF_CODE"]
    order_dwh["sales_office_code"] = order_header["SALES_BRANCH_CODE"]
    order_dwh["order_date"] = order_header["ORDER_DATE"].apply(util.convert_date)
    order_dwh["order_method"] = order_method["ORDER_METHOD_EN"]

    DWH_CONN.execute("DELETE FROM 'Order';")
    util.insert_data(order_dwh, destination=(DWH_CONN, "Order"), columns=order_dwh.columns)

def transferProductForecast():
    logger.info("Transferring ProductForecast")

    forecast = pd.read_sql("SELECT * FROM product_forecast;", SDM_CONN)
    
    forecast.rename(columns={
        "PRODUCT_NUMBER": "product_code",
        "YEAR": "year",
        "MONTH": "month",
        "EXPECTED_VOLUME": "expected_volume"
    }, inplace=True)
    
    DWH_CONN.execute("DELETE FROM ProductForecast;")
    util.insert_data(forecast, destination=(DWH_CONN, "ProductForecast"), columns=forecast.columns)

def transferInventoryLevel():
    logger.info("Transferring InventoryLevel")
    inventory_level = pd.read_sql("SELECT * FROM inventory_level;", SDM_CONN)

    inventory_level = inventory_level.rename(columns=(lambda c: c.lower()))
    inventory_level.rename(columns={
        "product_number": "product_code",
        "inventory_year": "year",
        "inventory_month": "month",
    }, inplace=True)

    DWH_CONN.execute("DELETE FROM InventoryLevel;")
    util.insert_data(inventory_level, destination=(DWH_CONN, "InventoryLevel"), columns=inventory_level.columns)

def transferCustomer():
    logger.info("Transferring Customer")

    customer = pd.read_sql("SELECT * FROM customer;", SDM_CONN)
    type = pd.read_sql("SELECT * FROM customer_type;", SDM_CONN)

    transfer_customer = pd.merge(customer, type, how="left", left_on="CUSTOMER_TYPE_CODE", right_on="CUSTOMER_TYPE_CODE")
    transfer_customer.drop("CUSTOMER_TYPE_CODE", axis=1, inplace=True)
    transfer_customer.rename(columns={
        "CUSTOMER_CODE": "customer_code",
        "CUSTOMER_CODEMR": "customer_hq_code",
        "COMPANY_NAME": "company_name",
        "CUSTOMER_TYPE_EN": "customer_type_en"
    }, inplace=True)

    DWH_CONN.execute("DELETE FROM Customer;")
    util.insert_data(transfer_customer, destination=(DWH_CONN, "Customer"), columns=transfer_customer.columns)

def transferOrderDetails():
    logger.info("Transferring OrderDetails")
    order_details = pd.read_sql("SELECT * FROM order_details;", SDM_CONN)
    product = pd.read_sql("SELECT * FROM product;", SDM_CONN)
    returned_item = pd.read_sql("SELECT * FROM returned_item;", SDM_CONN)
    return_reason = pd.read_sql("SELECT * FROM return_reason;", SDM_CONN)

    order_details = pd.merge(order_details, product, how="left", on="PRODUCT_NUMBER")
    order_details = pd.merge(order_details, returned_item, how = "left", on="ORDER_DETAIL_CODE")
    order_details = pd.merge(order_details, return_reason, how="left", on="RETURN_REASON_CODE")

    order_details = order_details.rename(columns=(lambda c: c.lower()))

    order_details.rename(columns={
        "order_number": "order_code",
        "product_number": "product_code",
        "return_description_en": "return_description",
    }, inplace=True)

    order_details.drop(["introduction_date", "product_type_code", "product_image", "language", "product_name", "description", "return_code", "return_reason_code"], axis=1, inplace=True)

    order_details["turnover_total"] = order_details["unit_sale_price"].map(float) * order_details["quantity"].map(int)

    DWH_CONN.execute("DELETE FROM OrderDetails;")
    util.insert_data(order_details, destination=(DWH_CONN, "OrderDetails"), columns=order_details.columns)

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
