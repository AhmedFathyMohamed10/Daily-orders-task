from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Customer, Product, Order, OrderItem
from decimal import Decimal


class CustomerModelTest(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            name="Test Customer",
            email="test@example.com",
            phone="+1-555-1234",
            address="123 Test St, Test City, TS"
        )

    def test_customer_creation(self):
        self.assertEqual(self.customer.name, "Test Customer")
        self.assertEqual(self.customer.email, "test@example.com")
        self.assertTrue(isinstance(self.customer, Customer))
        self.assertEqual(str(self.customer), "Test Customer")


class ProductModelTest(TestCase):
    def setUp(self):
        self.product = Product.objects.create(
            name="Test Product",
            description="A test product",
            price=Decimal("99.99"),
            stock=100
        )

    def test_product_creation(self):
        self.assertEqual(self.product.name, "Test Product")
        self.assertEqual(self.product.price, Decimal("99.99"))
        self.assertEqual(self.product.stock, 100)
        self.assertEqual(str(self.product), "Test Product")


class OrderModelTest(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            name="Test Customer",
            email="customer@example.com"
        )
        self.product = Product.objects.create(
            name="Test Product",
            price=Decimal("50.00"),
            stock=100
        )
        self.order = Order.objects.create(
            customer=self.customer,
            status="pending"
        )

    def test_order_creation(self):
        self.assertEqual(self.order.customer, self.customer)
        self.assertEqual(self.order.status, "pending")
        self.assertEqual(self.order.total_amount, Decimal("0.00"))


class OrderItemModelTest(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            name="Test Customer",
            email="customer@example.com"
        )
        self.product = Product.objects.create(
            name="Test Product",
            price=Decimal("50.00"),
            stock=100
        )
        self.order = Order.objects.create(
            customer=self.customer,
            status="pending"
        )

    def test_order_item_creation(self):
        order_item = OrderItem.objects.create(
            order=self.order,
            product=self.product,
            quantity=2,
            unit_price=Decimal("50.00")
        )
        self.assertEqual(order_item.total_price, Decimal("100.00"))
        self.assertEqual(self.order.total_amount, Decimal("100.00"))


class APITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.customer = Customer.objects.create(
            name="Test Customer",
            email="customer@example.com"
        )
        self.product = Product.objects.create(
            name="Test Product",
            price=Decimal("50.00"),
            stock=100
        )
        self.order = Order.objects.create(
            customer=self.customer,
            status="pending"
        )
        
        # Get JWT token
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    def test_get_customers(self):
        response = self.client.get('/api/customers/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_get_products(self):
        response = self.client.get('/api/products/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_get_orders(self):
        response = self.client.get('/api/orders/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_get_top_products(self):
        response = self.client.get('/api/orders/top_products/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_daily_sales(self):
        response = self.client.get('/api/orders/daily_sales/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
