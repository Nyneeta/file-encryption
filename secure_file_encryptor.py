# secure_file_encryptor.py
import os
os.environ['TK_SILENCE_DEPRECATION'] = '1'

import base64
import mimetypes
import smtplib
import secrets
import string
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from email.message import EmailMessage
import json
from datetime import datetime

from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.fernet import Fernet

# import auth helpers
from user_auth import sign_up_user, authenticate_user, get_password_input, show_password_help, test_connection

# ---------- EMAIL CREDENTIALS (Move to config file in production) ----------
PROJECT_EMAIL = "sweety15222006@gmail.com"
APP_PASSWORD = "kkvaynnzararushs"

# ---------- Enhanced Main GUI ----------
class FileEncryptionGUI:
    def __init__(self, root):
        """Create the enhanced GUI. 'root' must be a tk.Tk() instance."""
        self.root = root
        self.root.title("🔐 Secure File Encryption System")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        self.root.configure(bg='#1f2937')

        self.user = None
        self.selected_file = None
        self.operation_in_progress = False

        self.setup_styles()
        self.main_frame = ttk.Frame(self.root, padding=15, style="Main.TFrame")
        self.main_frame.pack(fill="both", expand=True)

        self.show_auth_screen()

    def setup_styles(self):
        """Enhanced styling for modern look"""
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        # Configure styles
        style.configure("Title.TLabel", font=("Helvetica", 20, "bold"), foreground='#10b981')
        style.configure("Subtitle.TLabel", font=("Helvetica", 12), foreground='#6b7280')
        style.configure("Info.TLabel", font=("Helvetica", 10), foreground='#9ca3af')
        style.configure("Success.TLabel", font=("Helvetica", 10), foreground='#10b981')
        style.configure("Error.TLabel", font=("Helvetica", 10), foreground='#ef4444')
        style.configure("Black.TLabel", font=("Helvetica", 11), foreground='#000000')
        
        style.configure("Custom.TButton", font=("Helvetica", 11, "bold"), padding=8)
        style.configure("Action.TButton", font=("Helvetica", 10, "bold"), padding=6)
        style.configure("Main.TFrame", background='#1f2937')
        dark_bg = '#374151'
        style.configure("Modern.TLabel", font=("Helvetica", 11), foreground='#e5e7eb', background=dark_bg)
        style.configure("Black.TLabel", font=("Helvetica", 11), foreground='#000000', background=dark_bg)
        style.configure("Title.TLabel", font=("Helvetica", 20, "bold"), foreground='#10b981', background=dark_bg)
        style.configure("Subtitle.TLabel", font=("Helvetica", 12), foreground='#6b7280', background=dark_bg)
        style.configure("Info.TLabel", font=("Helvetica", 10), foreground='#9ca3af', background=dark_bg)
        style.configure("Success.TLabel", font=("Helvetica", 10), foreground='#10b981', background=dark_bg)
        style.configure("Error.TLabel", font=("Helvetica", 10), foreground='#ef4444', background=dark_bg)
        style.configure("Custom.TButton", font=("Helvetica", 11, "bold"), padding=8, foreground='#ffffff', background='#10b981')
        style.map("Custom.TButton", background=[("active", "#059669")])
        style.configure("Action.TButton", font=("Helvetica", 10, "bold"), padding=6, foreground='#ffffff', background='#2563eb')
        style.map("Action.TButton", background=[("active", "#1d4ed8")])
    

    def clear_frame(self):
        """Clear all widgets from main frame"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    # --------- Authentication Screens ----------
    def show_auth_screen(self):
        """Enhanced authentication screen"""
        self.clear_frame()
        
        # Title section
        title_frame = ttk.Frame(self.main_frame, style="Main.TFrame")
        title_frame.pack(pady=(20,10))
        
        ttk.Label(title_frame, text="🔐 Secure File Encryption", style="Title.TLabel", foreground="#10b981").pack()
        ttk.Label(title_frame, text="Advanced File Security System", style="Subtitle.TLabel", foreground="#6b7280").pack(pady=(5,0))
        
        # Feature highlights
        features_frame = ttk.LabelFrame(self.main_frame, text="✨ Features", padding=10)
        features_frame.pack(pady=15, padx=20, fill="x")
        
        features = [
            "🔒 Military-grade AES-256 encryption",
            "📧 Email notifications for file operations",
            "🔑 Secure password-based key derivation",
            "👤 User authentication with MongoDB",
            "🗂️ Support for all file types"
        ]
        
        for feature in features:
            ttk.Label(features_frame, text=feature, style="Black.TLabel").pack(anchor="w", pady=2)

        # Authentication buttons
        auth_frame = ttk.Frame(self.main_frame, style="Main.TFrame")
        auth_frame.pack(pady=20)
        
        ttk.Button(auth_frame, text="🔑 Login", command=self.handle_login, 
                  style="Custom.TButton").pack(side="left", padx=10)
        ttk.Button(auth_frame, text="📝 Register", command=self.handle_register, 
                  style="Custom.TButton").pack(side="left", padx=10)
        
        # Help section
        help_frame = ttk.Frame(self.main_frame, style="Main.TFrame")
        help_frame.pack(pady=10)
        
        ttk.Button(help_frame, text="❓ Password Help", 
                  command=lambda: show_password_help(self.root), 
                  style="Action.TButton").pack()

        # Status label
        self.status_label = ttk.Label(self.main_frame, text="", style="Info.TLabel", foreground="#9ca3af")
        self.status_label.pack(pady=15)

    def handle_login(self):
        """Enhanced login dialog with validation"""
        if self.operation_in_progress:
            messagebox.showwarning("Please Wait", "An operation is in progress.")
            return
            
        dialog = tk.Toplevel(self.root)
        dialog.title("🔑 User Login")
        dialog.geometry("350x250")
        dialog.configure(bg='#374151')
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center the dialog
        dialog.geometry("+%d+%d" % (self.root.winfo_rootx() + 50, self.root.winfo_rooty() + 50))

        main_frame = ttk.Frame(dialog, padding=20)
        main_frame.pack(fill="both", expand=True)

        ttk.Label(main_frame, text="🔑 Login to Your Account", 
                 font=("Helvetica", 14, "bold")).pack(pady=(0,20))

        # Username field
        ttk.Label(main_frame, text="Username:", style="Modern.TLabel").pack(anchor="w", pady=(0,5))
        username_entry = ttk.Entry(main_frame, font=("Helvetica", 11))
        username_entry.pack(fill="x", pady=(0,15))

        # Password field
        ttk.Label(main_frame, text="Password:", style="Modern.TLabel").pack(anchor="w", pady=(0,5))
        password_entry = ttk.Entry(main_frame, show="*", font=("Helvetica", 11))
        password_entry.pack(fill="x", pady=(0,20))

        def attempt_login():
            username = username_entry.get().strip()
            password = password_entry.get()
            
            if not username or not password:
                messagebox.showerror("Error", "Please fill in all fields.", parent=dialog)
                return
                
            try:
                user = authenticate_user(username, password)
                if user:
                    self.user = user
                    dialog.destroy()
                    self.show_main_screen()
                else:
                    messagebox.showerror("Login Failed", 
                                       "Invalid username or password.", parent=dialog)
            except Exception as e:
                messagebox.showerror("Error", f"Login failed: {str(e)}", parent=dialog)

        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=10)
        
        ttk.Button(button_frame, text="Login", command=attempt_login,
                  style="Custom.TButton").pack(side="left", padx=(0,10))
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy,
                  style="Action.TButton").pack(side="left")

        username_entry.focus_set()
        
        # Enter key binding
        dialog.bind('<Return>', lambda e: attempt_login())
        self.root.wait_window(dialog)

    def handle_register(self):
        """Enhanced registration dialog with better validation"""
        if self.operation_in_progress:
            messagebox.showwarning("Please Wait", "An operation is in progress.")
            return
            
        dialog = tk.Toplevel(self.root)
        dialog.title("📝 User Registration")
        dialog.geometry("400x350")
        dialog.configure(bg='#374151')
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center the dialog
        dialog.geometry("+%d+%d" % (self.root.winfo_rootx() + 50, self.root.winfo_rooty() + 50))

        main_frame = ttk.Frame(dialog, padding=20)
        main_frame.pack(fill="both", expand=True)

        ttk.Label(main_frame, text="📝 Create New Account", 
                 font=("Helvetica", 14, "bold")).pack(pady=(0,20))

        # Form fields
        fields = []
        labels = ["Username:", "Email Address:", "Password:", "Confirm Password:"]
        
        for i, label in enumerate(labels):
            ttk.Label(main_frame, text=label, style="Modern.TLabel").pack(anchor="w", pady=(0,5))
            entry = ttk.Entry(main_frame, font=("Helvetica", 11))
            if i >= 2:  # Password fields
                entry.configure(show="*")
            entry.pack(fill="x", pady=(0,10))
            fields.append(entry)

        username_entry, email_entry, password_entry, confirm_entry = fields

        def attempt_register():
            username = username_entry.get().strip()
            email = email_entry.get().strip()
            password = password_entry.get()
            confirm = confirm_entry.get()
            
            if not all([username, email, password, confirm]):
                messagebox.showerror("Error", "Please fill in all fields.", parent=dialog)
                return
                
            if password != confirm:
                messagebox.showerror("Error", "Passwords do not match.", parent=dialog)
                return
                
            try:
                success, message = sign_up_user(username, email, password)
                if success:
                    messagebox.showinfo("Success", message, parent=dialog)
                    dialog.destroy()
                    # Auto-login after registration
                    self.user = {"username": username, "email": email}
                    self.show_main_screen()
                else:
                    messagebox.showerror("Registration Failed", message, parent=dialog)
            except Exception as e:
                messagebox.showerror("Error", f"Registration failed: {str(e)}", parent=dialog)

        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=15)
        
        ttk.Button(button_frame, text="Register", command=attempt_register,
                  style="Custom.TButton").pack(side="left", padx=(0,10))
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy,
                  style="Action.TButton").pack(side="left")

        username_entry.focus_set()
        dialog.bind('<Return>', lambda e: attempt_register())
        self.root.wait_window(dialog)

    # --------- Main Application Screen ----------
    def show_main_screen(self):
        """Enhanced main application interface"""
        self.clear_frame()
        
        # Header with user info
        header_frame = ttk.Frame(self.main_frame, style="Main.TFrame")
        header_frame.pack(fill="x", pady=(0,20))
        
        ttk.Label(header_frame, text=f"Welcome back, {self.user['username']}! 👋", 
                 style="Title.TLabel").pack()
        ttk.Label(header_frame, text=f"📧 {self.user.get('email', 'No email set')}", 
                 style="Subtitle.TLabel").pack(pady=(5,0))

        # File operations section
        ops_frame = ttk.LabelFrame(self.main_frame, text="📁 File Operations", padding=15)
        ops_frame.pack(fill="x", pady=10, padx=10)

        # File selection
        file_frame = ttk.Frame(ops_frame)
        file_frame.pack(fill="x", pady=(0,15))
        
        ttk.Label(file_frame, text="Selected File:", style="Modern.TLabel").pack(side="left")
        self.file_label = ttk.Label(file_frame, text="No file selected", 
                                   style="Info.TLabel", relief="sunken", padding=5)
        self.file_label.pack(side="left", padx=(10,0), fill="x", expand=True)
        
        ttk.Button(file_frame, text="📂 Browse", command=self.select_file_encrypt,
                  style="Action.TButton").pack(side="right", padx=(10,0))

        # Action buttons
        action_frame = ttk.Frame(ops_frame)
        action_frame.pack(fill="x", pady=10)
        
        ttk.Button(action_frame, text="🔒 Encrypt File", command=self.encrypt_file_action,
                  style="Custom.TButton").pack(side="left", padx=(0,10))
        ttk.Button(action_frame, text="🔓 Decrypt File", command=self.show_decrypt_picker,
                  style="Custom.TButton").pack(side="left", padx=(0,10))
        ttk.Button(action_frame, text="🔧 Test Database", command=self.test_db_connection,
                  style="Action.TButton").pack(side="left")

        # System info section
        info_frame = ttk.LabelFrame(self.main_frame, text="ℹ️ System Information", padding=10)
        info_frame.pack(fill="x", pady=10, padx=10)
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ttk.Label(info_frame, text=f"Current Time: {current_time}", 
                 style="Info.TLabel").pack(anchor="w")
        ttk.Label(info_frame, text="Encryption: AES-256 with PBKDF2-HMAC-SHA256", 
                 style="Info.TLabel").pack(anchor="w")

        # Project info section
        self.create_project_info_content(self.main_frame)

        # Status and logout
        status_frame = ttk.Frame(self.main_frame, style="Main.TFrame")
        status_frame.pack(fill="x", pady=15)
        
        self.status_label = ttk.Label(status_frame, text="Ready for operations", 
                                     style="Success.TLabel")
        self.status_label.pack()
        
        ttk.Button(status_frame, text="🚪 Logout", command=self.logout,
                  style="Action.TButton").pack(pady=10)

    
    def create_project_info_content(self, parent):
        """Create project information content with fixed alignment and colors"""
        dark_bg = '#374151'
        # Project overview
        overview_frame = tk.LabelFrame(parent, text="📋 Project Overview",
                                      bg=dark_bg, fg='#10b981',
                                      font=('Helvetica', 14, 'bold'))
        overview_frame.pack(fill='x', padx=20, pady=10)

        project_info = [
            ("Project Name", "File Encryption and Decryption"),
            ("Description", "Implementing Secured Encryption and Decryption Standards for Files which Contain Secured Data"),
            ("Project Start Date", "06-JULY-2025"),
            ("Project End Date", "30-JULY-2025"),
            ("Project Status", "Completed")
        ]
        for r, (label, value) in enumerate(project_info):
            ttk.Label(overview_frame, text=label + ":", style='Modern.TLabel').grid(row=r, column=0, sticky='w', padx=10, pady=2)
            ttk.Label(overview_frame, text=value, style='Subtitle.TLabel').grid(row=r, column=1, sticky='w', padx=10, pady=2)

        # Developer details
        dev_frame = tk.LabelFrame(parent, text="👥 Developer Details",
                                 bg=dark_bg, fg='#3b82f6',
                                 font=('Helvetica', 14, 'bold'))
        dev_frame.pack(fill='x', padx=20, pady=10)
        headers = ["Name", "Employee ID", "Email"]
        for c, h in enumerate(headers):
            ttk.Label(dev_frame, text=h, style='Modern.TLabel').grid(row=0, column=c, sticky='w', padx=10, pady=2)
        developers = [
            ("Nyneeta Rao Surabhi", "ST#IS#7446", "23r11a05y0@gcet.edu.in"),
            ("Talasila Sathvika", "ST#IS#7428", "sathvikatalasila8@gmail.com"),
            ("Ananya Pulla", "ST#IS#7463", "23r11a05m1@gcet.edu.in")
        ]
        for r, (name, emp_id, email) in enumerate(developers, start=1):
            ttk.Label(dev_frame, text=name, style='Modern.TLabel').grid(row=r, column=0, sticky='w', padx=10, pady=2)
            ttk.Label(dev_frame, text=emp_id, style='Modern.TLabel').grid(row=r, column=1, sticky='w', padx=10, pady=2)
            ttk.Label(dev_frame, text=email, style='Modern.TLabel').grid(row=r, column=2, sticky='w', padx=10, pady=2)

        # Company details
        company_frame = tk.LabelFrame(parent, text="🏢 Company Details",
                                     bg=dark_bg, fg='#a855f7',
                                     font=('Helvetica', 14, 'bold'))
        company_frame.pack(fill='x', padx=20, pady=10)
        company_info = [
            ("Company Name", "Supraja Technologies"),
            ("Email", "contact@suprajatechnologies.com"),
            ("Contact", "+91-9550055338"),
            ("Address", "Majjivari Street, Kothapeta,Vijayawada - 520001"),
            ("Website", "https://suprajatechnologies.com/")
        ]
        for r, (label, value) in enumerate(company_info):
            ttk.Label(company_frame, text=label + ":", style='Modern.TLabel').grid(row=r, column=0, sticky='w', padx=10, pady=2)
            ttk.Label(company_frame, text=value, style='Subtitle.TLabel').grid(row=r, column=1, sticky='w', padx=10, pady=2)
    
    def select_file_encrypt(self):
        """Select file for encryption with validation"""
        try:
            filepath = filedialog.askopenfilename(
                title="Select File to Encrypt",
                filetypes=[
                    ("All files", "*.*"),
                    ("Text files", "*.txt"),
                    ("Images", "*.jpg;*.jpeg;*.png;*.gif"),
                    ("Documents", "*.pdf;*.doc;*.docx"),
                ]
            )
            if filepath:
                if os.path.getsize(filepath) > 100 * 1024 * 1024:  # 100MB limit
                    messagebox.showwarning("File Too Large", 
                                         "File size exceeds 100MB limit.")
                    return
                self.selected_file = filepath
                filename = os.path.basename(filepath)
                self.file_label.config(text=f"{filename}")
                self.status_label.config(text=f"Selected: {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to select file: {str(e)}")

    def show_decrypt_picker(self):
        """Select and decrypt file"""
        try:
            filepath = filedialog.askopenfilename(
                title="Select Encrypted File to Decrypt",
                filetypes=[
                    ("Encrypted files", "*.encrypted;*.enc"),
                    ("All files", "*.*")
                ]
            )
            if filepath:
                self.selected_file = filepath
                filename = os.path.basename(filepath)
                self.file_label.config(text=f"{filename}")
                self.decrypt_file_action()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to select file: {str(e)}")

    def test_db_connection(self):
        """Test database connection with better feedback"""
        try:
            success, message = test_connection()
            if success:
                messagebox.showinfo("✅ Database Test", message)
                self.status_label.config(text="Database connection successful")
            else:
                messagebox.showerror("❌ Database Test", message)
                self.status_label.config(text="Database connection failed")
        except Exception as e:
            messagebox.showerror("Error", f"Database test failed: {str(e)}")

    def logout(self):
        """Secure logout with confirmation"""
        if self.operation_in_progress:
            messagebox.showwarning("Cannot Logout", 
                                 "Please wait for current operation to complete.")
            return
            
        if messagebox.askyesno("Confirm Logout", "Are you sure you want to logout?"):
            self.user = None
            self.selected_file = None
            self.show_auth_screen()

    # ---------- Enhanced Cryptography ----------
    def generate_key(self, password: str, salt: bytes) -> bytes:
        """Generate encryption key using PBKDF2"""
        try:
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=480000,  # Increased iterations for better security
            )
            return base64.urlsafe_b64encode(kdf.derive(password.encode('utf-8')))
        except Exception as e:
            raise Exception(f"Key generation failed: {str(e)}")

    def generate_random_password(self, length=16):
        """Generate cryptographically secure random password"""
        if length < 8:
            length = 8
        characters = string.ascii_letters + string.digits + "!@#$%^&*"
        return ''.join(secrets.choice(characters) for _ in range(length))

    # ---------- Enhanced Email System ----------
    def send_email_with_attachment(self, receiver_email, subject, body, attachment_path=None):
        """Send email with enhanced error handling"""
        try:
            msg = EmailMessage()
            msg["From"] = PROJECT_EMAIL
            msg["To"] = receiver_email
            msg["Subject"] = subject
            msg.set_content(body)

            if attachment_path and os.path.exists(attachment_path):
                mime_type, _ = mimetypes.guess_type(attachment_path)
                mime_type = mime_type or "application/octet-stream"
                maintype, subtype = mime_type.split("/", 1)
                
                with open(attachment_path, "rb") as f:
                    file_data = f.read()
                    
                msg.add_attachment(file_data, maintype=maintype, subtype=subtype,
                                 filename=os.path.basename(attachment_path))

            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as smtp:
                smtp.login(PROJECT_EMAIL, APP_PASSWORD)
                smtp.send_message(msg)
            return True, "Email sent successfully"
            
        except smtplib.SMTPAuthenticationError:
            return False, "Email authentication failed"
        except smtplib.SMTPException as e:
            return False, f"SMTP error: {str(e)}"
        except Exception as e:
            return False, f"Email sending failed: {str(e)}"

    # ---------- Enhanced File Operations ----------
    def encrypt_file_action(self):
        """Start file encryption with validation"""
        if self.operation_in_progress:
            messagebox.showwarning("Operation in Progress", 
                                 "Please wait for current operation to complete.")
            return
            
        if not self.selected_file:
            messagebox.showerror("No File Selected", "Please select a file to encrypt.")
            return
            
        if not os.path.exists(self.selected_file):
            messagebox.showerror("File Not Found", "Selected file no longer exists.")
            return

        password = get_password_input(self.root, "Enter encryption password", confirm=True)
        if not password:
            return
            
        if len(password) < 6:
            messagebox.showerror("Weak Password", "Password must be at least 6 characters long.")
            return

        self.operation_in_progress = True
        self.status_label.config(text="🔒 Encrypting file... Please wait")
        
        thread = threading.Thread(
            target=self.encrypt_file_thread,
            args=(self.selected_file, password, self.user.get("email")),
            daemon=True
        )
        thread.start()

    def encrypt_file_thread(self, file_path, password, user_email):
        """Enhanced encryption with better error handling"""
        try:
            # Read file
            with open(file_path, "rb") as f:
                original_data = f.read()

            if len(original_data) == 0:
                raise Exception("Cannot encrypt empty file")

            # Generate salt and key
            salt = os.urandom(16)
            key = self.generate_key(password, salt)
            fernet = Fernet(key)
            
            # Encrypt data
            encrypted_data = fernet.encrypt(original_data)

            # Create output file
            encrypted_path = file_path + ".encrypted"
            with open(encrypted_path, "wb") as f:
                f.write(salt + encrypted_data)

            # Create metadata file
            metadata = {
                "original_filename": os.path.basename(file_path),
                "original_size": len(original_data),
                "encrypted_size": len(encrypted_data),
                "timestamp": datetime.now().isoformat(),
                "user_email": user_email
            }
            
            metadata_path = encrypted_path + ".meta"
            with open(metadata_path, "w") as f:
                json.dump(metadata, f, indent=2)

            # Send email notification
            email_success = False
            if user_email:
                email_body = f"""File Encryption Notification

Your file '{os.path.basename(file_path)}' has been successfully encrypted.

Encryption Details:
- Original size: {len(original_data):,} bytes
- Encrypted size: {len(encrypted_data):,} bytes  
- Encryption time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

The encrypted file is attached to this email.

⚠️ Important: Keep your password safe - it cannot be recovered!
"""
                email_success, email_msg = self.send_email_with_attachment(
                    user_email, 
                    f"🔒 File Encrypted: {os.path.basename(file_path)}", 
                    email_body, 
                    encrypted_path
                )

            # Update GUI
            self.root.after(0, lambda: self.encryption_complete(encrypted_path, email_success, email_msg if not email_success else None))
            
        except Exception as e:
            self.root.after(0, lambda: self.encryption_failed(str(e)))

    def decrypt_file_action(self):
        """Start file decryption with validation"""
        if self.operation_in_progress:
            messagebox.showwarning("Operation in Progress", 
                                 "Please wait for current operation to complete.")
            return
            
        if not self.selected_file:
            messagebox.showerror("No File Selected", "Please select an encrypted file to decrypt.")
            return
            
        if not os.path.exists(self.selected_file):
            messagebox.showerror("File Not Found", "Selected file no longer exists.")
            return

        password = get_password_input(self.root, "Enter decryption password")
        if not password:
            return

        self.operation_in_progress = True
        self.status_label.config(text="🔓 Decrypting file... Please wait")
        
        thread = threading.Thread(
            target=self.decrypt_file_thread,
            args=(self.selected_file, password),
            daemon=True
        )
        thread.start()

    def decrypt_file_thread(self, encrypted_path, password):
        """Enhanced decryption with better error handling"""
        try:
            # Read encrypted file
            with open(encrypted_path, "rb") as f:
                raw_data = f.read()

            if len(raw_data) < 16:
                raise Exception("Invalid encrypted file format")

            # Extract salt and encrypted data
            salt = raw_data[:16]
            encrypted_data = raw_data[16:]

            # Generate key and decrypt
            key = self.generate_key(password, salt)
            fernet = Fernet(key)
            decrypted_data = fernet.decrypt(encrypted_data)

            # Determine output filename
            if encrypted_path.endswith(".encrypted"):
                output_path = encrypted_path[:-10]  # Remove .encrypted extension
            else:
                output_path = encrypted_path + ".decrypted"

            # Write decrypted file
            with open(output_path, "wb") as f:
                f.write(decrypted_data)

            # Read metadata if available
            metadata_path = encrypted_path + ".meta"
            user_email = None
            original_filename = os.path.basename(output_path)
            
            if os.path.exists(metadata_path):
                try:
                    with open(metadata_path, "r") as f:
                        metadata = json.load(f)
                        user_email = metadata.get("user_email")
                        original_filename = metadata.get("original_filename", original_filename)
                except Exception:
                    pass

            # Send email notification
            email_success = False
            email_msg = None
            if user_email:
                email_body = f"""File Decryption Notification

Your file '{original_filename}' has been successfully decrypted.

Decryption Details:
- Output file: {os.path.basename(output_path)}
- File size: {len(decrypted_data):,} bytes
- Decryption time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

The decrypted file is attached to this email.

✅ File successfully restored to its original format.
"""
                email_success, email_msg = self.send_email_with_attachment(
                    user_email,
                    f"🔓 File Decrypted: {original_filename}",
                    email_body,
                    output_path
                )

            # Update GUI
            self.root.after(0, lambda: self.decryption_complete(output_path, email_success, email_msg if not email_success else None))
            
        except Exception as e:
            # Try to send error notification email
            try:
                metadata_path = encrypted_path + ".meta"
                if os.path.exists(metadata_path):
                    with open(metadata_path, "r") as f:
                        metadata = json.load(f)
                        user_email = metadata.get("user_email")
                        if user_email:
                            error_body = f"""Decryption Failed Notification

Failed to decrypt file: {os.path.basename(encrypted_path)}

Error: {str(e)}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Please check:
- Correct password entered
- File is not corrupted
- File was encrypted with this system

Contact support if the problem persists.
"""
                            self.send_email_with_attachment(
                                user_email,
                                f"❌ Decryption Failed: {os.path.basename(encrypted_path)}",
                                error_body
                            )
            except Exception:
                pass
                
            self.root.after(0, lambda: self.decryption_failed(str(e)))

    # ---------- Enhanced GUI Feedback ----------
    def encryption_complete(self, encrypted_path, email_success, email_error=None):
        """Handle successful encryption"""
        self.operation_in_progress = False
        filename = os.path.basename(encrypted_path)
        
        success_msg = f"✅ File encrypted successfully!\n\nOutput: {filename}"
        if email_success:
            success_msg += "\n📧 Email notification sent."
        elif email_error:
            success_msg += f"\n⚠️ Email failed: {email_error}"
        else:
            success_msg += "\n📧 Email notification not sent."
            
        self.status_label.config(text="Encryption completed successfully", style="Success.TLabel")
        messagebox.showinfo("Encryption Complete", success_msg)

    def encryption_failed(self, error_message):
        """Handle encryption failure"""
        self.operation_in_progress = False
        self.status_label.config(text="Encryption failed", style="Error.TLabel")
        messagebox.showerror("Encryption Failed", f"❌ Encryption failed:\n\n{error_message}")

    def decryption_complete(self, output_path, email_success, email_error=None):
        """Handle successful decryption"""
        self.operation_in_progress = False
        filename = os.path.basename(output_path)
        
        success_msg = f"✅ File decrypted successfully!\n\nOutput: {filename}"
        if email_success:
            success_msg += "\n📧 Email notification sent."
        elif email_error:
            success_msg += f"\n⚠️ Email failed: {email_error}"
        else:
            success_msg += "\n📧 Email notification not sent."
            
        self.status_label.config(text="Decryption completed successfully", style="Success.TLabel")
        messagebox.showinfo("Decryption Complete", success_msg)

    def decryption_failed(self, error_message):
        """Handle decryption failure"""
        self.operation_in_progress = False
        self.status_label.config(text="Decryption failed", style="Error.TLabel")
        
        # Provide helpful error messages
        if "Invalid token" in error_message or "decrypt" in error_message.lower():
            error_message = "❌ Decryption failed: Incorrect password or corrupted file"
        elif "Invalid encrypted file format" in error_message:
            error_message = "❌ Invalid file: This doesn't appear to be an encrypted file"
        else:
            error_message = f"❌ Decryption failed: {error_message}"
            
        messagebox.showerror("Decryption Failed", error_message)


# ---------- Enhanced Main Entry Point ----------
def main():
    """Main application entry point with error handling"""
    try:
        # Create and configure root window
        root = tk.Tk()
        root.withdraw()  # Hide initially
        
        # Set window icon if available
        try:
            # Uncomment and modify path if you have an icon file
            # root.iconbitmap("icon.ico")
            pass
        except Exception:
            pass
            
        # Initialize application
        app = FileEncryptionGUI(root)
        
        # Center window on screen
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f"{width}x{height}+{x}+{y}")
        
        # Show window and start main loop
        root.deiconify()
        root.mainloop()
        
    except Exception as e:
        import traceback
        error_msg = f"Application startup failed:\n\n{str(e)}\n\nTraceback:\n{traceback.format_exc()}"
        
        # Try to show error in messagebox, fallback to console
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Startup Error", error_msg)
        except Exception:
            print("FATAL ERROR:", error_msg)


if __name__ == "__main__":
    main()
    
