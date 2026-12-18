"""
Run this script ONCE to create the MySQL database in XAMPP.
Make sure XAMPP MySQL is running before running this script.
Usage: python setup_db.py
"""
import pymysql

HOST = 'localhost'
PORT = 3306
USER = 'root'
PASS = ''
DB   = 'house_price_db'

conn = pymysql.connect(host=HOST, port=PORT, user=USER, password=PASS)
cursor = conn.cursor()
cursor.execute(f'CREATE DATABASE IF NOT EXISTS `{DB}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;')
conn.commit()
cursor.close()
conn.close()
print(f'[OK] Database "{DB}" is ready on {HOST}:{PORT}')
