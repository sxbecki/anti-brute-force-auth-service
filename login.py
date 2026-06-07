import os
import pyodbc
import bcrypt
from flask.cli import load_dotenv


load_dotenv()
connection_string = os.getenv("CONNECTION_STRING")

def get_user_by_username(cursor, username):
    cursor.execute(
        """
        SELECT UserID, Username, PasswordHash, IsActive
        FROM project.Users
        WHERE Username = ?;
        """,
        username
    )

    return cursor.fetchone()

def verify_password(plain_password, password_hash):
    plain_password_bytes = plain_password.encode("utf-8")
    password_hash_bytes = password_hash.encode("utf-8")

    return bcrypt.checkpw(plain_password_bytes, password_hash_bytes)

def save_login_attempt(cursor, username, is_successful):

    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    print(s.getsockname()[0])
    myip = s.getsockname()[0]
    s.close()

    cursor.execute(
        """
        INSERT INTO project.LoginAttempts
            (Username, IsSuccessful, IPAddress, UserAgent)
        VALUES
            (?, ?, ?, ?);
        """,
        username,
        is_successful,
        myip,
        "Python Console App"
    )


def is_account_locked(cursor, username):
    cursor.execute(
        """
        SELECT TOP 1 LockedUntil
        FROM project.AccountLocks
        WHERE Username = ?
          AND LockedUntil > SYSDATETIME()
        ORDER BY LockedUntil DESC;
        """,
        username
    )

    lock_record = cursor.fetchone()

    if lock_record is not None:
        return True
    else:
        return False


def max_count_recent_failed_attempts(cursor, username, conn):
    cursor.execute(
        """
        SELECT TOP 1 COUNT(*)
        FROM project.LoginAttempts
        WHERE Username = ?
        AND IsSuccessful = 0
        AND AttemptTime >= DATEADD(MINUTE, -?, SYSDATETIME())""", username, 2
    )
    attempts = cursor.fetchone()[0]
    print(attempts)
    if attempts >= 3:
        lock_account(cursor, username, conn)
        return True
    return False


def lock_account(cursor, username, conn):
    cursor.execute(
        """
        INSERT INTO project.AccountLocks
            (Username, LockedUntil, Reason)
        VALUES (?,
                DATEADD(MINUTE, ?, SYSDATETIME()),
                ?);
        """,
        username,
        3,
        'Too many failed login attempts'
    )

    conn.commit()



def login(username, password):
    conn = None
    cursor = None
    breakLogging = False

    try:
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()

        user = get_user_by_username(cursor, username)

        if user is None:
            save_login_attempt(cursor, username, 0)
            conn.commit()

            print("Failed: User does not exist")
            return False


        password_hash = user.PasswordHash
        is_active = user.IsActive


        if is_account_locked(cursor, username):
            print("Failed: Account is locked")
            return False


        if not is_active:
            save_login_attempt(cursor, username, 0)
            conn.commit()

            print("Failed: User has inactive status.")
            return False

        print('4')

        if breakLogging:
            return

        if verify_password(password, password_hash):
            save_login_attempt(cursor, username, 1)
            conn.commit()

            print(f"Welcome, {username}!")
            return True
        else:
            save_login_attempt(cursor, username, 0)
            conn.commit()

            print("Failed: Wrong password..")
            if max_count_recent_failed_attempts(cursor, username, conn):
                print('The account is locked due to too many failed attempts.')
            return False

    except pyodbc.Error as error:
        print("Could not access database:")
        print(error)
        return False

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()

def start_login():
    print("Hello fellow user! Please enter your username and password.")
    while True:
        test_username = input("Podaj login: ")
        test_password = input("Podaj hasło: ")
        if login(test_username, test_password):
           break