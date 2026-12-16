# PasswordLab

A Python desktop project for generating passwords and exploring encrypted local storage. The interface is in French. [Guide en français](GUIDE-FR.md)

**Educational prototype.** Use fictional accounts only. This project has not undergone an independent security audit.

## Run on Windows

With Python 3.14 and the Python launcher installed, open PowerShell in the project directory.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe interface.py
```

To build the unsigned Windows executable, run ` .\Construire.cmd` from PowerShell. The script runs the tests before packaging the app with PyInstaller.

## Try it

1. Generate a password, then open **Mon coffre** and create a unique test passphrase.
2. Save a fictional entry under **Boutique démo** in the **Achats** category. Mark it as a favorite.
3. Lock and reopen the vault. Search for the entry and try exporting an encrypted backup.

## How it works

| Module | Responsibility |
| --- | --- |
| main.py | Random generation with Python secrets, category constraints and entropy |
| interface.py and icones.py | CustomTkinter controls, icons and clipboard handling |
| coffre.py | SQLite persistence, encryption, migration and backup |
| fenetre.py | Search, editing, favorites and categories |
| test_passwordlab.py and test_v43.py | Generator checks, simulated UI actions and vault tests |

The generator rejects random strings that omit a required category. Inclusion-exclusion counts the remaining valid strings. Taking the base-2 logarithm of that count gives the entropy for this generator. The displayed score caps whole bits at 100. It cannot assess human-chosen passwords.

## Storage and limitations

The vault encrypts the collection of records with AES-256-GCM. Scrypt derives a key from the master passphrase using a 16-byte salt (N=131072, r=8, p=1). Each write uses a random 12-byte nonce.

The database lives in `%LOCALAPPDATA%\PasswordLab`. Losing the passphrase means losing access. Restoring a backup replaces the current records after a local safety copy. Unlocked data is present in memory. Clipboard history and other applications can retain copied text.

Keep databases, backups, credentials and personal screenshots out of version control.
