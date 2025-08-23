from django.core.management.base import BaseCommand
from order_management.models import Order, OrderItem, Customer, Product
from django.contrib.auth.models import User

class Command(BaseCommand):
    help = 'Delete all test data from the database'

    def handle(self, *args, **kwargs):
        self.stdout.write('🗑️ Clearing all test data from the database...\n')

        try:
            # Delete in correct order to respect foreign key constraints
            self.stdout.write('Deleting orders and order items...')
            OrderItem.objects.all().delete()
            Order.objects.all().delete()
            self.stdout.write('✅ Orders and items deleted successfully')

            self.stdout.write('\nDeleting customers...')
            Customer.objects.all().delete()
            self.stdout.write('✅ Customers deleted successfully')

            self.stdout.write('\nDeleting products...')
            Product.objects.all().delete()
            self.stdout.write('✅ Products deleted successfully')

            self.stdout.write('\nDeleting users...')
            # Delete all users except superusers
            User.objects.filter(is_superuser=False).delete()
            self.stdout.write('✅ Users deleted successfully')

            self.stdout.write('\n✨ All test data has been cleared successfully!')

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'\n❌ Error occurred while clearing data: {str(e)}'))
            raise
