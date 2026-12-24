ShopIT – Django E-Commerce Application

1. Project Overview

ShopIT is a Django-based e-commerce application that allows buyers to browse products from different vendors, add products to a shopping cart, place orders, and submit product reviews.

Users can register for an account and access buyer functionality. A buyer can also become a vendor and manage their own stores and products.

The application includes a REST API that allows authorised vendors to create stores, add products to their own stores, and retrieve reviews for their products. It also integrates with the JSONPlaceholder external API to retrieve and display sample posts.

2. Main Features

### Account Management
- User registration, login, and logout.
- Password reset functionality.
- Buyers can become vendors.
- Separate buyer and vendor workspace modes.
- Session-based authentication.

### Buyer Functionality
- Browse available stores and products.
- View individual store and product details.
- Add products to a shopping cart.
- Update product quantities or remove products from the cart.
- Place orders and view order confirmations.
- View order history and individual order details.
- Submit product reviews.

### Vendor Functionality
- Create and manage their own stores.
- Add, edit, and delete products belonging to their stores.
- View reviews associated with their own products.
- Respond to customer reviews.
- View and manage vendor-related functionality through the vendor workspace.

### Administrator Functionality
- Access the Django administration site.
- Manage application records and content, including inappropriate content.

### REST API
- Create stores through the API.
- Retrieve stores belonging to a specified vendor.
- Retrieve products belonging to a store.
- Add products to a vendor's own store.
- Retrieve reviews associated with a vendor's products.

### External API Integration
- Retrieve sample posts from JSONPlaceholder.
- Filter posts using an optional user ID.
- Display the retrieved post information in the application.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.14 | Programming language |
| Django 6.1.4 | Web application framework |
| Django REST Framework 3.18.3 | REST API functionality |
| MariaDB | Relational database |
| mysqlclient 2.3.2 | MariaDB database connection |
| Pillow 13.0.0 | Image handling and uploads |
| python-dotenv 1.2.4 | Loading environment variables |
| Requests 2.34.2 | External API requests |
| HTML, CSS and JavaScript | Front-end development |

## 4. Project Requirements

Before installing the application, ensure that you have:

- Python 3.14 or a compatible Python version.
- MariaDB installed and running.
- Git installed.
- A terminal application.
- A web browser.

## 5. Installation and Setup

Follow these steps to run ShopIT on a local machine.

### Step 1: Clone the repository

Clone the project from GitHub:

```bash
git clone https://github.com/NontuNyembezi/ShopIT.git
```

Navigate into the project directory:

```bash
cd ShopIT
```

### Step 2: Create a virtual environment

Create a Python virtual environment:

```bash
python3 -m venv venv
```

Activate the virtual environment on macOS or Linux:

```bash
source venv/bin/activate
```

### Step 3: Install the project dependencies

Install the required packages:

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

The project uses environment variables to store sensitive configuration information.

A template is provided in the `.env.example` file.

Create your own `.env` file by copying the template:

```bash
cp .env.example .env
```

Open `.env` and replace the placeholder values with your own configuration.

The following variables are required:

| Variable | Description |
|---|---|
| SECRET_KEY | A unique Django secret key |
| DEBUG | Enables or disables Django debug mode |
| DB_NAME | Name of the MariaDB database |
| DB_USER | MariaDB database username |
| DB_PASSWORD | Password for the MariaDB user |
| DB_HOST | Database host address |
| DB_PORT | MariaDB connection port |

Generate a new Django secret key using:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copy the generated value into the `SECRET_KEY` variable in `.env`.

For local development, `DEBUG=True` can be used.

### Step 5: Configure MariaDB

Ensure that the MariaDB service is running.

Create a database and database user if they do not already exist.

For example, connect to MariaDB and execute:

```sql
CREATE DATABASE shopit_db;

CREATE USER 'shopit_user'@'localhost'
IDENTIFIED BY 'your-own-database-password';

GRANT ALL PRIVILEGES ON shopit_db.*
TO 'shopit_user'@'localhost';

FLUSH PRIVILEGES;
```

Use your own database password and ensure that the database name, username, password, host, and port match the values in `.env`.

If the database and user already exist, you do not need to create them again.

### Step 6: Apply database migrations

Run the following command to create the database tables:

```bash
python manage.py migrate
```

### Step 7: Create an administrator account

To access the Django administration site, create a superuser:

```bash
python manage.py createsuperuser
```

Follow the terminal prompts to create the administrator account.

### Step 8: Start the development server

Run:

```bash
python manage.py runserver
```

Open the application in your browser:

http://127.0.0.1:8000/

To access the Django administration site:

http://127.0.0.1:8000/admin/

## 6. REST API Endpoints

The REST API is available under the `/api/` URL prefix.

The API uses Django REST Framework's Basic Authentication and `IsAuthenticatedOrReadOnly` as its default permission configuration. Individual API views also enforce the relevant vendor and ownership restrictions.

| HTTP Method | Endpoint | Access and functionality |
|---|---|---|
| POST | `/api/stores/` | Authenticated vendors can create stores. |
| GET | `/api/stores/<store_id>/products/` | Buyers and vendors can retrieve active products belonging to a store. |
| POST | `/api/stores/<store_id>/products/` | The authenticated vendor who owns the store can add products. |
| GET | `/api/vendors/<vendor_id>/stores/` | Users can retrieve stores belonging to a specified vendor. |
| GET | `/api/vendor/reviews/` | Authenticated vendors can retrieve reviews for their own products. |

### API Authentication and Permissions

- Store creation requires an authenticated vendor.
- Adding products requires an authenticated vendor who owns the relevant store.
- Product and store retrieval is available without authentication.
- Vendor review retrieval is restricted to authenticated vendors and their own products.
- Protected API operations enforce the relevant access restrictions.

## 7. External JSONPlaceholder API

ShopIT integrates with JSONPlaceholder to retrieve sample post data.

The application retrieves posts using the external `/posts` endpoint and displays the results on:

http://127.0.0.1:8000/external-posts/

Posts can also be filtered by user ID using a query parameter:

http://127.0.0.1:8000/external-posts/?user_id=1

The integration is implemented in:

`store/functions/jsonplaceholder.py`

The helper function makes a GET request, checks the response, processes the JSON data, and handles request errors.

The application displays the post ID, title, body, and user ID.

## 8. Email Configuration

ShopIT uses Django's console email backend during development.

When an order confirmation email is generated, its contents are printed in the terminal rather than sent through an external email service.

This allows the email functionality to be tested without configuring an external email provider.

## 9. Running Automated Tests

ShopIT includes automated tests for account functionality, store and product permissions, cart and checkout functionality, reviews, vendor responses, and REST API endpoints.

To run the complete test suite:

```bash
python manage.py test
```

To check the Django project configuration:

```bash
python manage.py check
```

To check whether model changes require new migrations:

```bash
python manage.py makemigrations --check --dry-run
```

## 10. Important Development Notes

- Activate the virtual environment before running Django commands.
- Ensure MariaDB is running before starting the application.
- Ensure that `.env` contains valid database credentials and a Django secret key.
- Uploaded product images are stored in the project's media directory.
- The development email backend prints email content in the terminal.
- The application uses session-based authentication for its web functionality.
- The configured session duration is 10 minutes, and sessions are also set to expire when the browser is closed.
- The application is configured for local development and should not be deployed to production without appropriate production security settings.