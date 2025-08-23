from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Sum, Subquery, OuterRef
from order_management.models import Customer, Product, Order, OrderItem
import random
from decimal import Decimal


class Command(BaseCommand):
    help = 'Generate large test data for performance testing'

    def add_arguments(self, parser):
        parser.add_argument(
            '--customers',
            type=int,
            default=30,
            help='Number of customers to create (default: 30)'
        )
        parser.add_argument(
            '--products',
            type=int,
            default=100,
            help='Number of products to create (default: 100)'
        )
        parser.add_argument(
            '--orders',
            type=int,
            default=10000,
            help='Number of orders to create (default: 10000)'
        )

    def handle(self, *args, **options):
        num_customers = options['customers']
        num_products = options['products']
        num_orders = options['orders']

        self.stdout.write(
            self.style.SUCCESS(
                f'Starting to generate {num_customers} customers, {num_products} products, and {num_orders} orders...'
            )
        )

        try:
            with transaction.atomic():
                # Create customers
                self.stdout.write('Creating customers...')
                customers = []
                for i in range(num_customers):
                    customer, created = Customer.objects.get_or_create(
                        email=f'customer{i}@example.com',
                        defaults={
                            'name': f'Customer {i}',
                            'phone': f'+1-555-{str(i).zfill(4)}',
                            'address': f'Address {i}, City, State'
                        }
                    )
                    customers.append(customer)
                
                self.stdout.write(
                    self.style.SUCCESS(f'Created {len(customers)} customers')
                )

                # Create products
                self.stdout.write('Creating products...')
                products = []
                for i in range(num_products):
                    product, created = Product.objects.get_or_create(
                        name=f'Product {i}',
                        defaults={
                            'description': f'Description for product {i}',
                            'price': Decimal(str(random.uniform(10.0, 1000.0))),
                            'stock': random.randint(100, 1000)
                        }
                    )
                    products.append(product)
                
                self.stdout.write(
                    self.style.SUCCESS(f'Created {len(products)} products')
                )

                # Generate orders
                self.stdout.write('Creating orders...')
                orders_to_create = []
                for i in range(num_orders):
                    customer = random.choice(customers)
                    order = Order(
                        customer=customer,
                        status=random.choice(['pending', 'processing', 'shipped', 'delivered']),
                        total_amount=0  # Will be updated after items are created
                    )
                    orders_to_create.append(order)
                
                # Bulk create orders
                created_orders = Order.objects.bulk_create(orders_to_create)
                self.stdout.write(
                    self.style.SUCCESS(f'Created {num_orders} orders')
                )

                # Generate order items
                self.stdout.write('Creating order items...')
                order_items_to_create = []
                for order in created_orders:
                    num_items = random.randint(1, 5)
                    for _ in range(num_items):
                        product = random.choice(products)
                        quantity = random.randint(1, 10)
                        unit_price = product.price
                        
                        order_item = OrderItem(
                            order=order,
                            product=product,
                            quantity=quantity,
                            unit_price=unit_price,
                            total_price=quantity * unit_price
                        )
                        order_items_to_create.append(order_item)
                
                # Bulk create order items
                OrderItem.objects.bulk_create(order_items_to_create)
                self.stdout.write(
                    self.style.SUCCESS(f'Created {len(order_items_to_create)} order items')
                )

                # Update order totals efficiently using a single query
                self.stdout.write('Updating order totals...')
                from django.db.models import Sum
                Order.objects.update(
                    total_amount=Subquery(
                        OrderItem.objects.filter(order=OuterRef('pk'))
                        .values('order')
                        .annotate(total=Sum('total_price'))
                        .values('total')
                    )
                )
                
                self.stdout.write(
                    self.style.SUCCESS('Successfully updated all order totals')
                )

            self.stdout.write(
                self.style.SUCCESS(
                    f'\n✅ Successfully generated test data:\n'
                    f'   - Customers: {num_customers}\n'
                    f'   - Products: {num_products}\n'
                    f'   - Orders: {num_orders}\n'
                    f'   - Total Order Items: {len(order_items_to_create)}'
                )
            )

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Failed to generate test data: {str(e)}')
            )
            raise
