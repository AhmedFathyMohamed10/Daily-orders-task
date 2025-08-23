# Django REST API - Orders Management System

A Django REST API for managing and reporting orders with JWT authentication, optimized database queries, and caching.

## Features

- **JWT Authentication**: Secure API access with JSON Web Tokens
- **Order Management**: Complete CRUD operations for orders, customers, and products
- **Performance Optimized**: Uses `select_related`, `prefetch_related`, and database aggregations
- **Caching**: Built-in caching for frequently accessed data
- **Test Data Generation**: Generate 100k+ test orders for performance testing
- **Admin Interface**: Full Django admin integration

## Models

- **Customer**: Name, email, phone, address
- **Product**: Name, description, price, stock
- **Order**: Customer, order date, status, total amount
- **OrderItem**: Order, product, quantity, unit price, total price

## API Endpoints

### Authentication
- `POST /api/auth/register/` - User registration
- `POST /api/auth/signin/` - User sign-in
- `POST /api/token/` - Get JWT access token (for existing users)
- `POST /api/token/refresh/` - Refresh JWT token

### Customers
- `GET /api/customers/` - List all customers
- `POST /api/customers/` - Create new customer
- `GET /api/customers/{id}/` - Get customer details
- `PUT /api/customers/{id}/` - Update customer
- `DELETE /api/customers/{id}/` - Delete customer

### Products
- `GET /api/products/` - List all products
- `POST /api/products/` - Create new product
- `GET /api/products/{id}/` - Get product details
- `PUT /api/products/{id}/` - Update product
- `DELETE /api/products/{id}/` - Delete product

### Orders
- `GET /api/orders/` - List all orders
- `POST /api/orders/` - Create new order
- `GET /api/orders/{id}/` - Get order details
- `PUT /api/orders/{id}/` - Update order
- `DELETE /api/orders/{id}/` - Delete order

### Special Endpoints
- `GET /api/orders/list_orders/` - List orders with customer info and products
- `GET /api/orders/top_products/` - Get top 5 selling products (cached)
- `GET /api/orders/daily_sales/` - Get daily sales totals (cached)
- `POST /api/orders/generate_test_data/` - Generate 100k test orders

## Setup Instructions

### Prerequisites
- Python 3.8+
- pip

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd daily-orders-task
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment**
   - Windows:
     ```bash
     .\venv\Scripts\Activate.ps1
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run the development server**
   ```bash
   python manage.py runserver
   ```

## Usage Examples

### 1. User Registration
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username": "newuser", "email": "user@example.com", "password": "securepass123"}'
```

### 2. User Sign-in
```bash
curl -X POST http://localhost:8000/api/auth/signin/ \
  -H "Content-Type: application/json" \
  -d '{"username": "newuser", "password": "securepass123"}'
```

### 3. Get JWT Token (for existing users)
```bash
curl -X POST http://localhost:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "your_username", "password": "your_password"}'
```

### 2. List Orders (with authentication)
```bash
curl -X GET http://localhost:8000/api/orders/list_orders/ \
  -H "Authorization: Bearer <your_access_token>"
```

### 3. Get Top Products
```bash
curl -X GET http://localhost:8000/api/orders/top_products/ \
  -H "Authorization: Bearer <your_access_token>"
```

### 4. Get Daily Sales
```bash
curl -X GET http://localhost:8000/api/orders/daily_sales/ \
  -H "Authorization: Bearer <your_access_token>"
```

### 5. Generate Test Data
```bash
curl -X POST http://localhost:8000/api/orders/generate_test_data/ \
  -H "Authorization: Bearer <your_access_token>"
```

## Performance Optimizations

### Database Queries
- **select_related**: Used for foreign key relationships (Order → Customer)
- **prefetch_related**: Used for reverse foreign key relationships (Order → OrderItems → Products)
- **Database Aggregations**: Uses Django ORM aggregations for calculations

### Caching
- **Top Products**: Cached for 15 minutes
- **Daily Sales**: Cached for 30 minutes
- **Local Memory Cache**: Uses Django's built-in cache backend

### Bulk Operations
- **Test Data Generation**: Uses bulk_create for efficient data insertion
- **Order Updates**: Bulk updates for order totals

## Admin Interface

Access the Django admin at `http://localhost:8000/admin/` to:
- Manage customers, products, and orders
- View order details with inline order items
- Search and filter data
- Monitor system performance

## Testing Performance

1. **Generate Test Data**: Use the `/api/orders/generate_test_data/` endpoint
2. **Monitor Response Times**: Check API response times with large datasets
3. **Database Queries**: Use Django Debug Toolbar to analyze query performance
4. **Cache Hit Rates**: Monitor cache effectiveness

## Production Considerations

- **Database**: Consider PostgreSQL for production use
- **Cache**: Use Redis or Memcached for distributed caching
- **Security**: Disable DEBUG mode and configure proper CORS settings
- **Monitoring**: Add logging and performance monitoring
- **Rate Limiting**: Implement API rate limiting for production

## API Response Format

All API responses follow this format:
```json
{
  "data": [...],
  "message": "Success",
  "status": "success"
}
```

## Error Handling

The API includes comprehensive error handling:
- **400**: Bad Request (validation errors)
- **401**: Unauthorized (authentication required)
- **403**: Forbidden (permission denied)
- **404**: Not Found (resource not found)
- **500**: Internal Server Error

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions, please open an issue in the GitHub repository.
