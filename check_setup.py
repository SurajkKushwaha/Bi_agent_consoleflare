import os,sqlite3
import pandas as pd
import duckdb
from dotenv import load_dotenv
from langchain_groq import ChatGroq


load_dotenv()
print('API KEy : ',os.getenv('GROQ_API_KEY'))


con = sqlite3.connect('data/sql_database/sales.db')

print('Orders in DB : ',pd.read_sql("SELECT COUNT(*) FROM orders",con))

print('Target rows : ',len(pd.read_excel('data/excel/targets_2018.xlsx',sheet_name = 'Monthly_Targets')))

print('Reviews : ',len(pd.read_csv('data/csv/order_reviews.csv')))

print('Promos : ',len(pd.read_csv("data/csv/order_reviews.csv")))


print('DuckDB Wroks : ',duckdb.sql('SELECT 1 + 1').fetchall())

llm = ChatGroq( model = 'openai/gpt-oss-120b')

print('LLM Response : ',llm.invoke('Reply with just : ready').content)



