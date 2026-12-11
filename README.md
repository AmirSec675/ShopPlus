# 🛒 ShopPlus

A Django-based E-commerce Platform

ShopPlus is a personal full-stack web development project built with Python and Django. It is designed as a general online marketplace where users can browse products, manage shopping carts, save favorites, and place orders.

## ✨ Features

- User registration and login using mobile numbers
- Product browsing and category filtering
- Product search
- Shopping cart management
- Favorites system
- Address management
- Checkout and order placement
- Order tracking codes
- Inventory and stock management
- Django admin panel for managing products and orders
- Responsive RTL interface with Persian language support

## 🛠️ Technologies

- Python
- Django
- SQLite
- HTML5
- CSS3
- JavaScript
- Bootstrap: Not used

## 📁 Project Structure

```text
ShopPlus/
├── shopplus/
│ ├── shopplus/
│ ├── store/
│ ├── manage.py
│ ├── requirements.txt
│ ├── README.md
│ └── .gitignore
```

## ⚙️ Installation

1. Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
```

2. Enter the project directory:

```bash
cd shopplus
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate it on Windows:

```cmd
venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Create a `.env` file and configure:

```env
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=
DJANGO_CSRF_TRUSTED_ORIGINS=
```

7. Apply migrations:

```bash
python manage.py migrate
```

8. Run the development server:

```bash
python manage.py runserver
```

## 👨‍💻 Project Status

This project is under development and is being prepared as a personal portfolio project.

## 📌 Author

Developed as a personal project using Python and Django.

