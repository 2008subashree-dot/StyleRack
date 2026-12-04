# StyleRack – Online Clothing Showcase

**StyleRack** is a fashion e-commerce website built using Python Flask, SQLite, HTML, CSS and JavaScript. It provides an interactive platform where users can explore clothing collections, view product details, add items to their shopping bag and place demo orders.

## Features

- Attractive fashion-focused homepage
- Clothing collections displayed using HTML figure and figcaption elements
- Product catalogue with search and category filtering
- Individual product detail pages
- User registration and login
- Shopping bag with quantity management
- Demo checkout and order history
- Admin dashboard for product and order management
- SQLite database integration
- Responsive styling and interactive user interface

## Technologies Used

- **Frontend:** HTML5, CSS3, JavaScript
- **Backend:** Python, Flask
- **Database:** SQLite
- **Version Control:** Git and GitHub

## How to Run on Windows

1. Install Python 3.10 or newer.
2. Open the project folder in VS Code.
3. Open the terminal.
4. Install the required packages:

```bat
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

5. Start the application:

```bat
.venv\Scripts\python.exe app.py
```

6. Open your browser and visit:

`http://127.0.0.1:5000`

## Demo Admin Login

- Email: `admin@stylerack.local`
- Password: `ChangeThisAdmin123`

These are local demonstration credentials. Change them before any public deployment.

## Project Team

Developed as a team project for the web development contest.

## Note

This is an educational demonstration project. Checkout creates demo orders and does not process real payments. It is not intended for production use without additional security and payment integration.