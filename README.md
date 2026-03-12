# 🔐 Secure Password Manager

A terminal-based password manager with Fernet encryption, master password protection, and clipboard support.

## 📁 Project Structure

```
password_manager/
├── main.py                  # Entry point & main menu
├── requirements.txt         # Project dependencies
├── .gitignore               # Files excluded from Git
│
├── core/                    # Business logic
│   ├── __init__.py
│   ├── auth.py              # Master password login
│   ├── crypto.py            # Fernet encryption / decryption
│   └── passwords.py         # Add / show / search / delete / copy
│
├── utils/                   # Helper modules
│   ├── __init__.py
│   ├── storage.py           # File read/write (vault.dat)
│   └── generator.py         # Random password generator & clipboard
│
└── data/                    # Auto-created at runtime — NOT committed
    ├── secret.key           # Fernet encryption key
    ├── master_password.txt  # SHA-256 hashed master password
    └── vault.dat            # Encrypted password records
```

> ⚠️ The `data/` folder is created automatically on first run. It is listed in `.gitignore` and should **never** be committed.

## 🚀 Installation

```bash
# 1. Clone the repository
git clone https://github.com/your-username/password-manager.git
cd password-manager

# 2. (Recommended) Create a virtual environment
python -m venv venv
source venv/bin/activate      # macOS / Linux
venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run
python main.py
```

## ✨ Features

| # | Feature | Description |
|---|---------|-------------|
| 1 | ➕ Add password | Save a new site/username/password entry |
| 2 | 📋 Show passwords | Reveal all stored passwords after confirmation |
| 3 | 🔍 Search password | Search by site name (partial match supported) |
| 4 | ⚡ Copy to clipboard | Copy a password directly to your clipboard |
| 5 | 🗑️ Delete password | Remove an entry after confirmation |
| 6 | 💡 Generate password | Auto-generate a strong 12-character password |

## 🔒 Security

- **Fernet encryption** — symmetric AES-128-CBC with HMAC-SHA256 integrity check
- **SHA-256 master password** — master password is never stored in plaintext
- **vault.dat** — all passwords are stored encrypted, never as plaintext
- **secret.key** — encryption key is stored locally and excluded from Git

## 📦 Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `cryptography` | ≥ 41.0.0 | Fernet encryption |
| `pyperclip` | ≥ 1.8.2 | Clipboard access |
