import create_user
import login

def choice():
    print("Welcome!")
    print("Login: 1, Create account: 2, Exit: 3")
    x = int(input("Enter your choice: "))
    match x:
        case 1:
            login.start_login()
        case 2:
            create_user.provideLoginDatails()
choice()