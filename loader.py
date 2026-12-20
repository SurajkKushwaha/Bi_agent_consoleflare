from dotenv import load_dotenv
load_dotenv()
import os
import sqlite3
import duckdb
import pandas as pd

# read from all the sources

# SQL database

sql_con = sqlite3.connect('data/sql_database/sales.db')
customers = pd.read_sql('Select * from customers',sql_con)
products    = pd.read_sql("SELECT * FROM products", sql_con)
sellers     = pd.read_sql("SELECT * FROM sellers", sql_con)
orders      = pd.read_sql("SELECT * FROM orders", sql_con)
order_items = pd.read_sql("SELECT * FROM order_items", sql_con)
payments    = pd.read_sql("SELECT * FROM payments", sql_con)

sql_con.close()


# excel (two sheets)
targets = pd.read_excel('data/excel/targets_2018.xlsx',sheet_name ='Monthly_Targets')
region_map =  pd.read_excel('data/excel/targets_2018.xlsx',sheet_name ='Region_Map')

# Google sheets
promos = pd.read_csv('data/google_sheets/promo_calendar.csv')
# csv
reviews = pd.read_csv('data/csv/order_reviews.csv')


# fixing dates

for col in ["order_purchase_timestamp", "order_approved_at",
            "order_delivered_customer_date", "order_estimated_delivery_date"]:
    orders[col]=pd.to_datetime(orders[col])

#     csv
reviews['review_creation_date']    = pd.to_datetime(reviews['review_creation_date'])
# google sheets
promos['start_date'] = pd.to_datetime(promos['start_date'],format = 'mixed')
promos['end_date'] = pd.to_datetime(promos['end_date'],format = 'mixed')









# tables = {
#     "duckdb table name ": source
# }

tables = {
    "customers": customers, "products": products, "sellers": sellers,
    "orders": orders, "order_items": order_items, "payments": payments,
    "targets": targets, "region_map": region_map,
    "promos": promos, "reviews": reviews,
}



con = duckdb.connect('data/warehouse.duckdb')

for name,df in tables.items():
    con.execute(f'CREATE OR REPLACE TABLE {name} AS SELECT * FROM df')
    print(name,'----------------------',df)

con.close()

print('DONE : WAREHOUSE.DUCKDB IS READY !!! ')
































































