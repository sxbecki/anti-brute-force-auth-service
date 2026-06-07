import os
import bcrypt
import pyodbc
from flask.cli import load_dotenv

load_dotenv()

connection_string = os.getenv("CONNECTION_STRING")

def provideLoginDatails():
    print("Hello fellow user!\nYou are about to create your new account. Please, provide login details.")
    while True:
        newLogin = input('Login: ')
        newPassowrd = input('Password: ')
        repeatPassword = input('Repeat Password: ')
        if newLogin == "" or newPassowrd == "":
            print('Username and password are required.')
        elif repeatPassword !=  newPassowrd:
            print('Passwords do not match.')
        else:
            break
    createNewAccount(newLogin, newPassowrd)

def hash_password(plain_password):
    password_bytes = plain_password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password_bytes, salt)
    return hashed_password.decode("utf-8")

def createNewAccount(login, password):
    try:
        print('Connecting to database...')
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()
        password_hash = hash_password(password)

        print("Connected!")

        cursor.execute("INSERT INTO project.Users (Username, PasswordHash) VALUES (?,?);",
                        login, password_hash)
        print("Successfully created new account!")
        conn.commit()

    except pyodbc.Error as error:
        print("Connection error!:")
        print(error)