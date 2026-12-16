@echo off
setlocal
cd /d "%~dp0"
py -3 -m venv .venv || goto erreur
set "PY=.venv\Scripts\python.exe"
"%PY%" -m pip install -r requirements.txt "pyinstaller>=6.16,<7" || goto erreur
"%PY%" -m unittest -v test_passwordlab test_v43 || goto erreur
"%PY%" icones.py || goto erreur
"%PY%" -m PyInstaller --clean --onefile --windowed --collect-all customtkinter --icon PasswordLab.ico --name PasswordLab interface.py || goto erreur
echo Fichier cree : dist\PasswordLab.exe
explorer.exe dist
pause
exit /b 0
:erreur
echo Echec de la construction. Consultez le message ci-dessus.
pause
exit /b 1
