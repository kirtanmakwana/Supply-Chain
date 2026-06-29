# Snack Supply Chain Store

A web application built using Django for managing and ordering authentic Indian snacks like Khakhra, Chakri, and Gathiya.

## Features
- **Product Catalog:** View snacks by categories with detailed information and variants (weights, flavors, packaging).
- **Shopping Cart:** Add, remove, and update quantities dynamically.
- **Checkout & Payment:** Simple checkout workflow tracking order items and payment reference numbers.
- **Backend Admin Dashboard:** Superuser panel to view live user activity, track revenue, manage orders, and update products.

---

## Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone <your-repository-url>
   cd supplychain
   ```

2. **Set up a Virtual Environment (Recommended):**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables:**
   - Copy `.env.example` to a new file named `.env` in the `supplychain` directory.
   - Generate a secure `SECRET_KEY` and update the value in `.env`.
   - Update `DEBUG` and `ALLOWED_HOSTS` based on your environment.

5. **Run Migrations & Start Server:**
   ```bash
   cd supplychain
   python manage.py migrate
   python manage.py runserver
   ```

---

## Screenshots

### Home Page
![Home Page](supplychain/screenshot/Screenshot%20from%202026-06-20%2017-48-22.png)

### Product Detail Page
![Product Detail Page](supplychain/screenshot/Screenshot%20from%202026-06-20%2017-48-33.png)

### Contact Us Page
![Contact Us Page](supplychain/screenshot/Screenshot%20from%202026-06-20%2017-51-41.png)
