DROP DATABASE IF EXISTS affordable_housing;

CREATE DATABASE affordable_housing;

USE affordable_housing;

CREATE TABLE housing_data (

    id INT AUTO_INCREMENT PRIMARY KEY,

    indicator_code VARCHAR(30),

    indicator_name TEXT,

    dimension TEXT,

    theme TEXT,

    workbook VARCHAR(100),

    sheet_name VARCHAR(100),

    sheet_title TEXT,

    country_name VARCHAR(100),

    country_code VARCHAR(10),

    year INT,

    attribute TEXT,

    numeric_value DOUBLE,

    standardized_value DOUBLE,

    value_type VARCHAR(30),

    is_percent_metric BOOLEAN
);
SHOW VARIABLES LIKE 'secure_file_priv';
DESCRIBE housing_data;
DESCRIBE housing_data;
DROP TABLE housing_data;
CREATE TABLE housing_data (

    id INT AUTO_INCREMENT PRIMARY KEY,

    indicator_code VARCHAR(30),
    indicator_name TEXT,
    dimension TEXT,
    theme TEXT,
    workbook VARCHAR(150),
    sheet_name VARCHAR(150),
    sheet_title TEXT,
    sheet_subtitle TEXT,

    country_name VARCHAR(100),
    country_code VARCHAR(10),

    year INT,
    period VARCHAR(50),

    attribute TEXT,
    value_text TEXT,

    numeric_value DOUBLE,
    standardized_value DOUBLE,

    value_type VARCHAR(30),
    is_percent_metric BOOLEAN,

    country_was_forward_filled BOOLEAN,

    source_row INT,
    source_column VARCHAR(20)
);
USE affordable_housing;
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/master_oecd_affordable_housing_clean.csv'
INTO TABLE housing_data
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(
indicator_code,
indicator_name,
dimension,
theme,
workbook,
sheet_name,
sheet_title,
sheet_subtitle,
country_name,
country_code,
year,
period,
attribute,
value_text,
numeric_value,
standardized_value,
value_type,
is_percent_metric,
country_was_forward_filled,
source_row,
source_column
);
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/master_oecd_affordable_housing_sql.csv'
INTO TABLE housing_data
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(
indicator_code,
indicator_name,
dimension,
theme,
workbook,
sheet_name,
sheet_title,
sheet_subtitle,
country_name,
country_code,
year,
period,
attribute,
value_text,
numeric_value,
standardized_value,
value_type,
is_percent_metric,
country_was_forward_filled,
source_row,
source_column
);
DROP TABLE housing_data;
CREATE TABLE housing_data (

    id INT AUTO_INCREMENT PRIMARY KEY,

    indicator_code VARCHAR(30),
    indicator_name TEXT,
    dimension TEXT,
    theme TEXT,
    workbook VARCHAR(150),
    sheet_name VARCHAR(150),
    sheet_title TEXT,
    sheet_subtitle TEXT,

    country_name VARCHAR(100),
    country_code VARCHAR(10),

    year INT NULL,

    period VARCHAR(50),

    attribute TEXT,
    value_text TEXT,

    numeric_value DOUBLE NULL,
    standardized_value DOUBLE NULL,

    value_type VARCHAR(30),
    is_percent_metric TINYINT(1),

    country_was_forward_filled TINYINT(1),

    source_row INT NULL,
    source_column VARCHAR(20)
);
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/master_oecd_affordable_housing_sql.csv'
INTO TABLE housing_data
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(
indicator_code,
indicator_name,
dimension,
theme,
workbook,
sheet_name,
sheet_title,
sheet_subtitle,
country_name,
country_code,
@year,
period,
attribute,
value_text,
numeric_value,
standardized_value,
value_type,
is_percent_metric,
country_was_forward_filled,
source_row,
source_column
)
SET year = NULLIF(@year, '');