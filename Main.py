import mysql.connector as sql
import random
import datetime

# Database Connection
mydb = sql.connect(
    host="localhost",
    user="root",
    passwd="suraj@296",
    database="bank"
)
cursor = mydb.cursor()

def db_query(query):
    cursor.execute(query)
    result = cursor.fetchall()
    return result

def create_customer_table():
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            username VARCHAR(20) NOT NULL,
            password VARCHAR(20) NOT NULL,
            name VARCHAR(20) NOT NULL,
            age INTEGER NOT NULL,
            city VARCHAR(20) NOT NULL,
            balance INTEGER NOT NULL DEFAULT 0,
            account_number INTEGER NOT NULL,
            status BOOLEAN NOT NULL
        )
    ''')
    mydb.commit()

# Customer Class
class Customer:
    def __init__(self, username, password, name, age, city, account_number):
        self.username = username
        self.password = password
        self.name = name
        self.age = age
        self.city = city
        self.account_number = account_number

    def create_user(self):
        db_query(f"INSERT INTO customers VALUES ('{self.username}', '{self.password}', '{self.name}', {self.age}, '{self.city}', 0 , {self.account_number}, 1);")
        mydb.commit()

# Bank Services
class Bank:
    def __init__(self, username, account_number):
        self.username = username
        self.account_number = account_number
        self.create_transaction_table()

    def create_transaction_table(self):
        db_query("CREATE TABLE IF NOT EXISTS " + self.username +"_transaction (timedate VARCHAR(30),account_number INTEGER,remarks VARCHAR(30),amount INTEGER)")

    def balance_enquiry(self):
        temp = db_query(f"SELECT balance FROM customers WHERE username = '{self.username}';")
        print(f"{self.username} Balance: {temp[0][0]}")

    def deposit(self, amount):
        temp = db_query(f"SELECT balance FROM customers WHERE username = '{self.username}';")
        new_balance = amount + temp[0][0]
        db_query(f"UPDATE customers SET balance = {new_balance} WHERE username = '{self.username}';")
        mydb.commit()
        self.balance_enquiry()
        print(f"Deposited {amount} into account {self.account_number}")

    def withdraw(self, amount):
        temp = db_query(f"SELECT balance FROM customers WHERE username = '{self.username}';")
        if amount > temp[0][0]:
            print("Insufficient Balance")
        else:
            new_balance = temp[0][0] - amount
            db_query(f"UPDATE customers SET balance = {new_balance} WHERE username = '{self.username}';")
            mydb.commit()
            self.balance_enquiry()
            print(f"Withdrawn {amount} from account {self.account_number}")

    def fund_transfer(self, receiver_acc, amount):
        temp = db_query(f"SELECT balance FROM customers WHERE username = '{self.username}';")
        if amount > temp[0][0]:
            print("Insufficient Balance")
        else:
            receiver = db_query(f"SELECT balance, username FROM customers WHERE account_number = {receiver_acc};")
            if not receiver:
                print("Invalid Receiver Account")
            else:
                sender_new_balance = temp[0][0] - amount
                receiver_new_balance = receiver[0][0] + amount
                db_query(f"UPDATE customers SET balance = {sender_new_balance} WHERE username = '{self.username}';")
                db_query(f"UPDATE customers SET balance = {receiver_new_balance} WHERE account_number = {receiver_acc};")
                mydb.commit()
                print(f"Transferred {amount} to account {receiver_acc}")

# User Registration
class Register:
    @staticmethod
    def sign_up():
        username = input("Enter Username: ")
        password = input("Enter Password: ")
        name = input("Enter Full Name: ")
        age = int(input("Enter Age: "))
        city = input("Enter City: ")
        account_number = random.randint(10000000, 99999999)
        if db_query(f"SELECT * FROM customers WHERE username = '{username}';"):
            print("Username already exists")
        else:
            customer = Customer(username, password, name, age, city, account_number)
            customer.create_user()
            Bank(username, account_number)
            print("Account created successfully!")

    @staticmethod
    def sign_in():
        username = input("Enter Username: ")
        temp = db_query(f"SELECT password FROM customers WHERE username = '{username}';")
        if temp:
            while True:
                password = input("Enter Password: ")
                if temp[0][0] == password:
                    print("Sign-in Successful")
                    return username
                else:
                    print("Incorrect Password. Try Again.")
        else:
            print("Username not found.")
            return None

# Main Program
if __name__ == "__main__":
    create_customer_table()
    print("Welcome to the Banking System")
    while True:
        try:
            choice = int(input("1. Sign Up\n2. Sign In\nChoice: "))
            if choice == 1:
                Register.sign_up()
            elif choice == 2:
                user = Register.sign_in()
                if user:
                    account_number = db_query(f"SELECT account_number FROM customers WHERE username = '{user}';")[0][0]
                    bank = Bank(user, account_number)
                    while True:
                        action = int(input("\n1. Balance Enquiry\n2. Deposit\n3. Withdraw\n4. Fund Transfer\n5. Exit\nChoice: "))
                        if action == 1:
                            bank.balance_enquiry()
                        elif action == 2:
                            amount = int(input("Enter amount to deposit: "))
                            bank.deposit(amount)
                        elif action == 3:
                            amount = int(input("Enter amount to withdraw: "))
                            bank.withdraw(amount)
                        elif action == 4:
                            receiver_acc = int(input("Enter Receiver Account Number: "))
                            amount = int(input("Enter Amount to Transfer: "))
                            bank.fund_transfer(receiver_acc, amount)
                        elif action == 5:
                            print("Thank you for using our services!")
                            break
                        else:
                            print("Invalid Choice")
            else:
                print("Invalid Option")
        except ValueError:
            print("Enter a valid number.")
