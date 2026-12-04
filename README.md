# StyleRack — Local e-commerce starter

A learning/demo e-commerce application built with Flask, SQLite, HTML, CSS and JavaScript.

## Run on Windows

1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Open Terminal → New Terminal.
4. Run:

```bat
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

5. Open http://127.0.0.1:5000

If PowerShell blocks activation, use Command Prompt in VS Code, or run:
```bat
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

## Demo admin login

- Email: `admin@stylerack.local`
- Password: `ChangeThisAdmin123`

Change the demo admin password before using this anywhere beyond your own laptop. The admin credentials can be set with environment variables `STYLERACK_ADMIN_EMAIL` and `STYLERACK_ADMIN_PASSWORD` before the first run.

## Included

- Product catalogue with seeded sample products
- Search and category filtering
- Registration and login with hashed passwords
- Session-based shopping bag and quantity updates
- Demo checkout and order history
- Admin product creation and order-status updates
- SQLite database created automatically

## Important limitations

This is a local learning project. Checkout records a demo order and does **not** take payments. It is not production-ready: before public deployment, configure a strong secret key, secure cookies, CSRF protection, input validation, rate limiting, backups, and a real payment provider. Never collect or store card details yourself.
