CREATE TABLE CustomerHeadquarters (
    customer_hq_code INT,
    customer_name TEXT,
    address TEXT,
    address_addition TEXT,
    city TEXT,
    region TEXT,
    postal_zone TEXT,
    country_code TEXT,
    phone TEXT,
    fax TEXT,
    language TEXT,
    segment_name TEXT,
    segment_description TEXT,

    PRIMARY KEY(customer_hq_code)
);

CREATE TABLE SalesDemographic (
    demographic_code INT,
    customer_hq_code INT,
    sales_percent INT,
    upper_age INT,
    lower_age INT,

    PRIMARY KEY (demographic_code),
    FOREIGN KEY (customer_hq_code) REFERENCES CustomerHeadquarters (customer_hq_code)
);

CREATE TABLE CustomerStore_History (
    sk INT,
    active_from DATE,
    active_to DATE,
    customer_store_code INT,
    customer_code INT,
    address TEXT,
    address_addition TEXT,
    city TEXT,
    state TEXT,
    zipcode TEXT,
    country_code INT,
    country_en TEXT,
    country_flag_image TEXT,
    territory_name_en TEXT,
    active_indicator BOOLEAN,

    PRIMARY KEY (sk),
    FOREIGN KEY (customer_code) REFERENCES Customer (customer_code)
);
CREATE VIEW CustomerStore AS SELECT
    customer_store_code,
    customer_code,
    address,
    address_addition,
    city,
    state,
    zipcode,
    country_code,
    country_en,
    country_flag_image,
    territory_name_en,
    active_indicator
FROM CustomerStore_History WHERE active_to IS NULL;

CREATE TABLE CustomerContact_History (
    sk INT,
    active_from DATE,
    active_to DATE,
    customer_contact_code INT,
    customer_store_code INT,
    first_name TEXT,
    last_name TEXT,
    job_position_en TEXT,
    extension TEXT,
    fax TEXT,
    e_mail TEXT,
    gender TEXT,

    PRIMARY KEY (sk),
    FOREIGN KEY (customer_store_code) REFERENCES CustomerStore_History (sk)
);
CREATE VIEW CustomerContact AS SELECT
    customer_contact_code,
    customer_store_code,
    first_name,
    last_name,
    job_position_en,
    extension,
    fax,
    e_mail,
    gender
FROM CustomerContact_History WHERE active_to IS NULL;

CREATE TABLE SalesOffice (
    sales_office_code INT,
    address TEXT,
    address_addition TEXT,
    city TEXT,
    region TEXT,
    postal_zone TEXT,
    country_code TEXT,

    PRIMARY KEY (sales_office_code)
);

CREATE TABLE Training (
    year INT,
    sales_representative_code INT,
    course_code INT,
    course_description TEXT,

    PRIMARY KEY (year, sales_representative_code, course_code),
    FOREIGN KEY (sales_representative_code) REFERENCES SalesRepresentative (sales_representative_code)
);

CREATE TABLE SalesTarget (
    sales_representative_code INT,
    year DATE,
    month DATE,
    sales_target TEXT,
    customer_code INT,
    customer_name TEXT,
    product_code INT,

    PRIMARY KEY (sales_representative_code, year, month, customer_code, product_code),
    FOREIGN KEY (sales_representative_code) REFERENCES SalesRepresentative (sales_representative_code),
    FOREIGN KEY (customer_code) REFERENCES Customer (Customer),
    FOREIGN KEY (product_code) REFERENCES Product (product_code)
);

CREATE TABLE Product (
    product_code INT,
    introduction_date DATE,
    product_image TEXT,
    language TEXT,
    description TEXT,
    product_name TEXT,
    product_line_en TEXT,
    product_type_en TEXT,

    PRIMARY KEY (product_code)
);

CREATE TABLE SalesRepresentative (
    sales_representative_code INT,
    first_name TEXT,
    last_name TEXT,
    position_en TEXT,
    work_phone TEXT,
    extension TEXT,
    fax TEXT,
    email TEXT,
    date_hired DATE,
    sales_office_code INT,
    manager_code INT,

    PRIMARY KEY (sales_representative_code),
    FOREIGN KEY (sales_office_code) REFERENCES SalesOffice (sales_office_code),
    FOREIGN KEY (manager_code) REFERENCES SalesRepresentative (sales_representative_code)
);

CREATE TABLE Satisfaction (
    year YEAR,
    sales_representative_code INT,
    satisfaction_type_description TEXT,

    PRIMARY KEY (year, sales_representative_code),
    FOREIGN KEY (sales_representative_code) REFERENCES SalesRepresentative (sales_representative_code)
);

CREATE TABLE "Order" (
    order_code INT,
    customer_store_code INT,
    sales_representative_code INT,
    sales_office_code INT,
    order_date DATE,
    order_method TEXT,

    PRIMARY KEY (order_code),
    FOREIGN KEY (customer_store_code) REFERENCES CustomerStore_History (sk),
    FOREIGN KEY (sales_office_code) REFERENCES SalesOffice (sales_office_code),
    FOREIGN KEY (sales_representative_code) REFERENCES SalesRepresentative (sales_representative_code)
);

CREATE TABLE ProductForecast (
    product_code INT,
    year TEXT,
    month TEXT,
    expected_volume INT,

    PRIMARY KEY (product_code, year, month),
    FOREIGN KEY (product_code) REFERENCES Product (product_code)
);

CREATE TABLE InventoryLevel (
    product_code INT,
    year TEXT,
    month TEXT,
    inventory_count INT,

    PRIMARY KEY (product_code, year, month),
    FOREIGN KEY (product_code) REFERENCES Product (product_code)
);

CREATE TABLE Customer (
    customer_code INT,
    customer_hq_code INT,
    company_name TEXT,
    customer_type_en TEXT,
    
    PRIMARY KEY (customer_code),
    FOREIGN KEY (customer_hq_code) REFERENCES CustomerHeadquarters (customer_hq_code)
);

CREATE TABLE OrderDetails (
    order_detail_code INT,
    order_code INT,
    product_code INT,
    quantity INT,
    unit_cost REAL,
    unit_price REAL,
    unit_sale_price REAL,
    production_cost REAL,
    margin REAL,
    turnover_total REAL,
    return_date DATE,
    return_description TEXT,
    return_quantity INT,
    
    PRIMARY KEY (order_detail_code),
    FOREIGN KEY (order_code) REFERENCES "Order" (order_code),
    FOREIGN KEY (product_code) REFERENCES Product (product_code)
);