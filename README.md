Secure File Encryption Project

A Python-based GUI application for encrypting and decrypting files with password protection, built using Tkinter and Cryptography.

Features
- File encryption and decryption using strong cryptographic algorithms
- User authentication system
- MongoDB integration for storing user credentials
- Cross-platform support (Windows, macOS)

Requirements

Python Version
- Python 3.10 or above

Python Dependencies
Install the required Python packages:
pip install cryptography pymongo

Note for macOS users:
If Tkinter is not working, install it with:
brew install python-tk

How to Run

1. Clone the repository
git clone https://github.com/<yourusername>/secure-file-encryptor.git
cd secure-file-encryptor

2. Create a virtual environment
python3 -m venv venv
source venv/bin/activate   (On macOS/Linux)
venv\Scripts\activate      (On Windows)

3. Install dependencies
pip install cryptography pymongo

4. Run the program
python secure_file_encryptor.py

Known Issues
- Works on Windows out-of-the-box  
- On macOS, Tkinter GUI may open behind other windows. If this happens:
  Use Cmd + Tab to switch to the Python app
  Or edit the code to make the Tkinter window always appear on top
