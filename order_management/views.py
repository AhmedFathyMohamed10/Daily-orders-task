from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Sum, Count, Avg, Q, F, OuterRef, Subquery, DecimalField
from django.db.models.functions import Coalesce
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.core.cache import cache
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Customer, Product, Order, OrderItem
from .serializers import (
    CustomerSerializer, ProductSerializer, OrderSerializer, 
    OrderCreateSerializer, TopProductSerializer, DailySalesSerializer
)
from rest_framework.pagination import PageNumberPagination


class UserRegistrationView(APIView):
    """User registration endpoint"""
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        try:
            username = request.data.get('username')
            email = request.data.get('email')
            password = request.data.get('password')
            
            # Validate required fields
            if not username or not email or not password:
                return Response({
                    'error': 'Username, email, and password are required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Check if user already exists
            if User.objects.filter(username=username).exists():
                return Response({
                    'error': 'Username already exists'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            if User.objects.filter(email=email).exists():
                return Response({
                    'error': 'Email already exists'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'message': 'User registered successfully',
                'user_id': user.id,
                'username': user.username,
                'email': user.email,
                'tokens': {
                    'access': str(refresh.access_token),
                    'refresh': str(refresh)
                }
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({
                'error': f'Registration failed: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UserSignInView(APIView):
    """User sign-in endpoint"""
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        try:
            username = request.data.get('username')
            password = request.data.get('password')
            
            # Validate required fields
            if not username or not password:
                return Response({
                    'error': 'Username and password are required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Authenticate user
            user = authenticate(username=username, password=password)
            
            if user is None:
                return Response({
                    'error': 'Invalid credentials'
                }, status=status.HTTP_401_UNAUTHORIZED)
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'message': 'Sign-in successful',
                'user_id': user.id,
                'username': user.username,
                'email': user.email,
                'tokens': {
                    'access': str(refresh.access_token),
                    'refresh': str(refresh)
                }
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'error': f'Sign-in failed: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [permissions.IsAuthenticated]


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = PageNumberPagination
    page_size = 10

    def get_queryset(self):
        return Order.objects.select_related('customer').prefetch_related(
            'items',
            'items__product'
        ).order_by('-created_at')

    def list(self, request, *args, **kwargs):
        # Get base queryset with all needed relations
        queryset = self.get_queryset()
        
        # Calculate totals using a subquery
        from django.db.models import OuterRef, Subquery, DecimalField
        from django.db.models.functions import Coalesce
        
        # Subquery to calculate total for each order
        totals_subquery = OrderItem.objects.filter(order=OuterRef('pk'))\
            .values('order')\
            .annotate(total=Sum('total_price'))\
            .values('total')

        # Update all orders with their calculated totals
        Order.objects.all().update(
            total_amount=Coalesce(
                Subquery(totals_subquery, output_field=DecimalField()),
                0,
                output_field=DecimalField()
            )
        )
        
        # Now get the paginated results with updated totals
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        # Update total before returning single order
        instance.update_total_amount()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        return OrderSerializer

    def list(self, request, *args, **kwargs):
        """Override list method for better performance"""
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            # Get IDs of orders in current page
            order_ids = [order.id for order in page]
            
            # Fetch orders with related data and total amount for just this page
            orders = Order.objects.filter(id__in=order_ids)\
                .select_related('customer')\
                .prefetch_related('items__product')\
                .annotate(
                    total_amount=Sum('items__total_price')
                )
            
            serializer = self.get_serializer(orders, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    @method_decorator(cache_page(60 * 15))  # Cache for 15 minutes
    def top_products(self, request):
        """Get top 5 selling products"""
        cache_key = 'top_5_products'
        cached_data = cache.get(cache_key)
        
        if cached_data:
            return Response(cached_data)
        
        top_products = OrderItem.objects.values('product__id', 'product__name')\
            .annotate(
                total_quantity=Sum('quantity'),
                total_revenue=Sum('total_price')
            )\
            .order_by('-total_quantity')[:5]
        
        # Convert to list to avoid QuerySet issues
        top_products = list(top_products)
        
        serializer = TopProductSerializer(top_products, many=True)
        data = serializer.data
        
        # Cache the result
        cache.set(cache_key, data, 60 * 15)  # 15 minutes
        
        return Response(data)

    @action(detail=False, methods=['get'])
    @method_decorator(cache_page(60 * 30))  # Cache for 30 minutes
    def daily_sales(self, request):
        """Get daily sales totals grouped by date"""
        cache_key = 'daily_sales_data'
        cached_data = cache.get(cache_key)
        
        if cached_data:
            return Response(cached_data)
        
        daily_sales = Order.objects.values('order_date__date')\
            .annotate(
                total_orders=Count('id'),
                total_revenue=Sum('total_amount'),
                average_order_value=Avg('total_amount')
            )\
            .order_by('-order_date__date')
        
        # Convert to list to avoid QuerySet issues
        daily_sales = list(daily_sales)
        
        serializer = DailySalesSerializer(daily_sales, many=True)
        data = serializer.data
        
        # Cache the result
        cache.set(cache_key, data, 60 * 30)  # 30 minutes
        
        return Response(data)

    @action(detail=False, methods=['post'])
    def generate_test_data(self, request):
        """Generate large test data (e.g., 100k orders)"""
        from django.db import transaction
        import random
        from decimal import Decimal
        
        try:
            with transaction.atomic():
                # Create customers if they don't exist
                customers = []
                for i in range(1000):
                    customer, created = Customer.objects.get_or_create(
                        email=f'customer{i}@example.com',
                        defaults={
                            'name': f'Customer {i}',
                            'phone': f'+1-555-{str(i).zfill(4)}',
                            'address': f'Address {i}, City, State'
                        }
                    )
                    customers.append(customer)
                
                # Create products if they don't exist
                products = []
                for i in range(100):
                    product, created = Product.objects.get_or_create(
                        name=f'Product {i}',
                        defaults={
                            'description': f'Description for product {i}',
                            'price': Decimal(str(random.uniform(10.0, 1000.0))),
                            'stock': random.randint(100, 1000)
                        }
                    )
                    products.append(product)
                
                # Generate orders
                orders_to_create = []
                order_items_to_create = []
                
                for i in range(100000):  # 100k orders
                    customer = random.choice(customers)
                    order = Order(
                        customer=customer,
                        status=random.choice(['pending', 'processing', 'shipped', 'delivered'])
                    )
                    orders_to_create.append(order)
                
                # Bulk create orders
                Order.objects.bulk_create(orders_to_create)
                
                # Generate order items
                for order in Order.objects.all():
                    num_items = random.randint(1, 5)
                    for _ in range(num_items):
                        product = random.choice(products)
                        quantity = random.randint(1, 10)
                        unit_price = product.price
                        
                        order_item = OrderItem(
                            order=order,
                            product=product,
                            quantity=quantity,
                            unit_price=unit_price
                        )
                        order_items_to_create.append(order_item)
                
                # Bulk create order items
                OrderItem.objects.bulk_create(order_items_to_create)
                
                # Update order totals
                for order in Order.objects.all():
                    total = sum(item.total_price for item in order.items.all())
                    order.total_amount = total
                
                Order.objects.bulk_update(Order.objects.all(), ['total_amount'])
                
                return Response({
                    'message': 'Successfully generated 100,000 test orders',
                    'customers_created': len(customers),
                    'products_created': len(products),
                    'orders_created': 100000
                }, status=status.HTTP_201_CREATED)
                
        except Exception as e:
            return Response({
                'error': f'Failed to generate test data: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
