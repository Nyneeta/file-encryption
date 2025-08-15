# user_auth.py
import hashlib
import re
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pymongo import MongoClient

# ---------- MongoDB config (keep as your own) ----------
MONGO_URI = "mongodb+srv://user_15:mango15@file-encryption.yojukwu.mongodb.net/?retryWrites=true&w=majority&appName=file-encryption"
client = MongoClient(MONGO_URI)
db = client["file-encryption"]
users_col = db["users"]

# ---------- Utilities ----------
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def is_valid_email(email: str) -> bool:
    return re.match(r"[^@]+@[^@]+\.[^@]+", email) is not None

# ---------- Core functions ----------
def sign_up_user(username: str, email: str, password: str):
    """Register a new user. Returns (True, msg) or (False, msg)."""
    username = (username or "").strip()
    email = (email or "").strip()
    password = password or ""

    if not username or not email or not password:
        return False, "All fields are required."

    if not is_valid_email(email):
        return False, "Invalid email format."

    if users_col.find_one({"username": username}):
        return False, "Username already exists."

    if users_col.find_one({"email": email}):
        return False, "Email already registered."

    if len(password) < 6:
        return False, "Password must be at least 6 characters."

    hashed = hash_password(password)
    users_col.insert_one({"username": username, "email": email, "password_hash": hashed})
    return True, "Registration successful."

def authenticate_user(username: str, password: str):
    """Return user dict (username,email) if credentials correct, else None."""
    if not username or not password:
        return None
    hashed = hash_password(password)
    user = users_col.find_one({"username": username, "password_hash": hashed})
    if user:
        return {"username": user["username"], "email": user.get("email")}
    return None

def test_connection():
    """Test MongoDB connection. Returns (True, message) or (False, message)"""
    try:
        client.admin.command("ping")
        return True, "✅ Database connection successful."
    except Exception as e:
        return False, f"❌ Database connection failed: {e}"

# ---------- Simple GUI helper dialogs (used by main GUI) ----------
def get_password_input(parent, title="Enter Password", confirm=False):
    """
    Pops up a simple password dialog (blocking). If confirm=True it asks to confirm.
    Returns the password (string) or None if cancelled.
    """
    dialog = tk.Toplevel(parent)
    dialog.title(title)
    dialog.resizable(False, False)
    dialog.transient(parent)
    dialog.grab_set()

    ttk.Label(dialog, text=title, padding=(10, 8)).pack(anchor="w")
    pwd_var = tk.StringVar()
    entry = ttk.Entry(dialog, textvariable=pwd_var, show="*", width=40)
    entry.pack(padx=10)

    confirm_var = tk.StringVar()
    if confirm:
        ttk.Label(dialog, text="Confirm Password:", padding=(10, 8)).pack(anchor="w")
        confirm_entry = ttk.Entry(dialog, textvariable=confirm_var, show="*", width=40)
        confirm_entry.pack(padx=10)

    result = {"pwd": None}

    def on_ok():
        p = pwd_var.get()
        if confirm and p != confirm_var.get():
            messagebox.showerror("Error", "Passwords do not match.", parent=dialog)
            return
        result["pwd"] = p
        dialog.destroy()

    def on_cancel():
        dialog.destroy()

    btn_frame = ttk.Frame(dialog)
    btn_frame.pack(pady=10)
    ttk.Button(btn_frame, text="OK", command=on_ok).pack(side="left", padx=5)
    ttk.Button(btn_frame, text="Cancel", command=on_cancel).pack(side="left", padx=5)

    entry.focus_set()
    parent.wait_window(dialog)
    return result["pwd"]

def show_password_help(parent=None):
    parent = parent or (tk._default_root if tk._default_root else None)
    dialog = tk.Toplevel(parent) if parent else tk.Tk()
    dialog.title("Password Help")
    dialog.geometry("360x220")
    dialog.transient(parent)
    ttk.Label(dialog, text="Password Guidelines", font=("Arial", 12, "bold")).pack(pady=10)
    text = (
        "• Use at least 8 characters\n"
        "• Mix upper and lower case\n"
        "• Include numbers and special characters\n"
        "• Avoid dictionary words\n"
        "• Use a password manager if possible"
    )
    ttk.Label(dialog, text=text, justify="left").pack(padx=10, pady=10)
    ttk.Button(dialog, text="OK", command=dialog.destroy).pack(pady=10)
