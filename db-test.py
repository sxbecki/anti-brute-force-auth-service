import os
import dotenv
import pyodbc

dotenv.load_dotenv()

connection_string = os.getenv("CONNECTION_STRING")

try:
    connection = pyodbc.connect(connection_string)
    cursor = connection.cursor()
    print("Connection successful")

except pyodbc.Error as e:
    print("Connection Failed")
    print(e)