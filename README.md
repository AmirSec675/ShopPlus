ShopPlus

A Django-Based E-Commerce Platform

ShopPlus is a web-based e-commerce project built with Python and Django. It provides essential online shopping features, including product browsing, user accounts, shopping carts, favorites, address management, and order tracking.

Features

- User Authentication: User registration and login using phone numbers.
- Product Catalog: Browse products and product categories.
- Shopping Cart: Add products, update quantities, and manage cart items.
- Favorites: Save and manage favorite products.
- Address Management: Add and manage multiple delivery addresses.
- Checkout: Place orders using saved delivery addresses.
- Order Management: Create orders and track them using unique tracking codes.
- Inventory Management: Manage product stock and prevent orders exceeding available inventory.
- Admin Panel: Manage products and store data through Django Admin.
- Responsive Interface: RTL-oriented Persian interface designed for a better shopping experience.

Technologies Used

- Python
- Django
- SQLite
- HTML
- CSS
- JavaScript

Project Structure

ShopPlus/
├── shopplus/
│ ├── settings.py
│ ├── urls.py
│ └── wsgi.py
├── store/
│ ├── migrations/
│ ├── templates/
│ ├── models.py
│ ├── views.py
│ ├── urls.py
│ └── admin.py
├── manage.py
├── requirements.txt
└── README.md

Installation and Setup

1. Clone the repository:

git clone https://github.com/AmirSec6725/ShopPlus.git
cd ShopPlus

2. Create and activate a virtual environment:

python -m venv venv

Windows:

venv\Scripts\activate

3. Install dependencies:

pip install -r requirements.txt

4. Create a ".env" file in the project root and configure the required environment variables:

DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=
DJANGO_CSRF_TRUSTED_ORIGINS=

Generate a secret key using Django's utility. Never publish your actual secret key.

5. Apply database migrations:

python manage.py migrate

6. Start the development server:

python manage.py runserver

Open the local development address:

"http://127.0.0.1:8000/"

Project Status

ShopPlus is an ongoing portfolio project. Its features and codebase may evolve as development continues.

Author

AmirSec6725

GitHub: https://github.com/AmirSec6725

## Project Screenshots

### Home Page
<img src="./screenshots/home.png" width="700">

### Store Page
<img src="./screenshots/store.png" width="700">

### Shopping Cart
<img src="./screenshots/cart.png" width="700">