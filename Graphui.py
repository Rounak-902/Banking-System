import tkinter as tk
from tkinter import messagebox, simpledialog
import mysql.connector as sql
import random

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
    return cursor.fetchall()

def update_db(query):
    cursor.execute(query)
    mydb.commit()

# Main Application Class
class BankingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Banking System")
        self.root.geometry("500x400")
        self.root.configure(bg="#f5f5f5")
        self.username = ""
        self.create_login_screen()
    
    def create_login_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        tk.Label(self.root, text="Banking System", font=("Arial", 18, "bold"), bg="#f5f5f5").pack(pady=20)
        tk.Label(self.root, text="Username:").pack()
        self.username_entry = tk.Entry(self.root)
        self.username_entry.pack()
        
        tk.Label(self.root, text="Password:").pack()
        self.password_entry = tk.Entry(self.root, show="*")
        self.password_entry.pack()
        
        tk.Button(self.root, text="Login", command=self.login, bg="#007BFF", fg="white").pack(pady=5)
        tk.Button(self.root, text="Sign Up", command=self.create_signup_screen, bg="#28A745", fg="white").pack()
    
    def create_signup_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        tk.Label(self.root, text="Sign Up", font=("Arial", 18, "bold"), bg="#f5f5f5").pack(pady=10)
        tk.Label(self.root, text="Username:").pack()
        self.new_username = tk.Entry(self.root)
        self.new_username.pack()
        
        tk.Label(self.root, text="Password:").pack()
        self.new_password = tk.Entry(self.root, show="*")
        self.new_password.pack()
        
        tk.Label(self.root, text="Full Name:").pack()
        self.full_name = tk.Entry(self.root)
        self.full_name.pack()
        
        tk.Label(self.root, text="Age:").pack()
        self.age = tk.Entry(self.root)
        self.age.pack()
        
        tk.Label(self.root, text="City:").pack()
        self.city = tk.Entry(self.root)
        self.city.pack()
        
        tk.Button(self.root, text="Create Account", command=self.register_user, bg="#28A745", fg="white").pack(pady=5)
        tk.Button(self.root, text="Back", command=self.create_login_screen).pack()
    
    def register_user(self):
        username = self.new_username.get()
        password = self.new_password.get()
        name = self.full_name.get()
        age = self.age.get()
        city = self.city.get()
        account_number = random.randint(10000000, 99999999)
        
        if db_query(f"SELECT * FROM customers WHERE username='{username}'"): 
            messagebox.showerror("Error", "Username already exists!")
            return
        
        update_db(f"INSERT INTO customers VALUES ('{username}', '{password}', '{name}', {age}, '{city}', 0, {account_number}, 1)")
        messagebox.showinfo("Success", "Account created successfully!\nyour account number is "+str(account_number))
        self.create_login_screen()
    
    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        temp = db_query(f"SELECT password FROM customers WHERE username='{username}'")
        
        if temp and temp[0][0] == password:
            self.username = username
            self.create_dashboard()
        else:
            messagebox.showerror("Error", "Invalid Username or Password!")
    
    def create_dashboard(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        tk.Label(self.root, text=f"Welcome, {self.username}!", font=("Arial", 16, "bold"), bg="#f5f5f5").pack(pady=10)
        tk.Button(self.root, text="Balance Enquiry", command=self.balance_enquiry, bg="#17A2B8", fg="white").pack(pady=5)
        tk.Button(self.root, text="Deposit", command=self.deposit_money, bg="#FFC107").pack(pady=5)
        tk.Button(self.root, text="Withdraw", command=self.withdraw_money, bg="#DC3545", fg="white").pack(pady=5)
        tk.Button(self.root, text="Fund Transfer", command=self.fund_transfer, bg="#6610F2", fg="white").pack(pady=5)
        tk.Button(self.root, text="Logout", command=self.create_login_screen, bg="#6C757D", fg="white").pack(pady=10)
    
    def balance_enquiry(self):
        balance = db_query(f"SELECT balance FROM customers WHERE username='{self.username}'")[0][0]
        messagebox.showinfo("Balance", f"Your current balance is: ₹{balance}")
    
    def deposit_money(self):
        amount = int(simpledialog.askstring("Deposit", "Enter amount to deposit:"))
        update_db(f"UPDATE customers SET balance = balance + {amount} WHERE username='{self.username}'")
        messagebox.showinfo("Success", f"Deposited ₹{amount} successfully!")
    
    def withdraw_money(self):
        amount = int(simpledialog.askstring("Withdraw", "Enter amount to withdraw:"))
        balance = db_query(f"SELECT balance FROM customers WHERE username='{self.username}'")[0][0]
        if amount > balance:
            messagebox.showerror("Error", "Insufficient Balance!")
        else:
            update_db(f"UPDATE customers SET balance = balance - {amount} WHERE username='{self.username}'")
            messagebox.showinfo("Success", f"Withdrawn ₹{amount} successfully!")
    
    def fund_transfer(self):
        receiver_acc = simpledialog.askstring("Fund Transfer", "Enter Receiver Account Number:")
        amount = int(simpledialog.askstring("Fund Transfer", "Enter Amount to Transfer:"))
        
        sender_balance = db_query(f"SELECT balance FROM customers WHERE username='{self.username}'")[0][0]
        receiver = db_query(f"SELECT balance, username FROM customers WHERE account_number={receiver_acc}")
        
        if not receiver:
            messagebox.showerror("Error", "Invalid Receiver Account!")
            return
        if amount > sender_balance:
            messagebox.showerror("Error", "Insufficient Balance!")
            return
        
        update_db(f"UPDATE customers SET balance = balance - {amount} WHERE username='{self.username}'")
        update_db(f"UPDATE customers SET balance = balance + {amount} WHERE account_number={receiver_acc}")
        messagebox.showinfo("Success", f"Transferred ₹{amount} to account {receiver_acc}")
    
if __name__ == "__main__":
    root = tk.Tk()
    app = BankingApp(root)
    root.mainloop()