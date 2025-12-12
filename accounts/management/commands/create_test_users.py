from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from orders.models import Stock

User = get_user_model()


class Command(BaseCommand):
    help = 'Create test users and sample data for development'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Creating test users...'))

        # Create Admin
        admin, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@trademanagement.com',
                'first_name': 'System',
                'last_name': 'Administrator',
                'employee_id': 'EMP001',
                'department': 'Administration',
                'role': User.Role.ADMIN,
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin.set_password('admin123456')
            admin.save()
            self.stdout.write(self.style.SUCCESS('✓ Created admin user'))
        else:
            self.stdout.write(self.style.WARNING('• Admin user already exists'))

        # Create Maker Users
        makers = [
            {
                'username': 'maker1',
                'email': 'maker1@trademanagement.com',
                'first_name': 'John',
                'last_name': 'Maker',
                'employee_id': 'EMP101',
                'department': 'Trading Desk',
                'password': 'maker123456',
            },
            {
                'username': 'maker2',
                'email': 'maker2@trademanagement.com',
                'first_name': 'Sarah',
                'last_name': 'Trader',
                'employee_id': 'EMP102',
                'department': 'Trading Desk',
                'password': 'maker123456',
            },
        ]

        for maker_data in makers:
            password = maker_data.pop('password')
            maker, created = User.objects.get_or_create(
                username=maker_data['username'],
                defaults={**maker_data, 'role': User.Role.MAKER}
            )
            if created:
                maker.set_password(password)
                maker.save()
                self.stdout.write(self.style.SUCCESS(f'✓ Created maker: {maker.username}'))
            else:
                self.stdout.write(self.style.WARNING(f'• Maker {maker.username} already exists'))

        # Create Checker Users
        checkers = [
            {
                'username': 'checker1',
                'email': 'checker1@trademanagement.com',
                'first_name': 'Mike',
                'last_name': 'Checker',
                'employee_id': 'EMP201',
                'department': 'Compliance',
                'password': 'checker123456',
            },
            {
                'username': 'checker2',
                'email': 'checker2@trademanagement.com',
                'first_name': 'Emily',
                'last_name': 'Approver',
                'employee_id': 'EMP202',
                'department': 'Risk Management',
                'password': 'checker123456',
            },
        ]

        for checker_data in checkers:
            password = checker_data.pop('password')
            checker, created = User.objects.get_or_create(
                username=checker_data['username'],
                defaults={**checker_data, 'role': User.Role.CHECKER}
            )
            if created:
                checker.set_password(password)
                checker.save()
                self.stdout.write(self.style.SUCCESS(f'✓ Created checker: {checker.username}'))
            else:
                self.stdout.write(self.style.WARNING(f'• Checker {checker.username} already exists'))

        # Create Viewer User
        viewer, created = User.objects.get_or_create(
            username='viewer1',
            defaults={
                'email': 'viewer1@trademanagement.com',
                'first_name': 'David',
                'last_name': 'Analyst',
                'employee_id': 'EMP301',
                'department': 'Reporting',
                'role': User.Role.VIEWER,
            }
        )
        if created:
            viewer.set_password('viewer123456')
            viewer.save()
            self.stdout.write(self.style.SUCCESS('✓ Created viewer user'))
        else:
            self.stdout.write(self.style.WARNING('• Viewer user already exists'))

        # Create Sample Stocks
        self.stdout.write(self.style.WARNING('\nCreating sample stock data...'))

        stocks_data = [
            {'symbol': 'AAPL', 'name': 'Apple Inc.', 'exchange': 'NASDAQ', 'sector': 'Technology', 'industry': 'Consumer Electronics'},
            {'symbol': 'GOOGL', 'name': 'Alphabet Inc.', 'exchange': 'NASDAQ', 'sector': 'Technology', 'industry': 'Internet Services'},
            {'symbol': 'MSFT', 'name': 'Microsoft Corporation', 'exchange': 'NASDAQ', 'sector': 'Technology', 'industry': 'Software'},
            {'symbol': 'TSLA', 'name': 'Tesla Inc.', 'exchange': 'NASDAQ', 'sector': 'Automotive', 'industry': 'Electric Vehicles'},
            {'symbol': 'AMZN', 'name': 'Amazon.com Inc.', 'exchange': 'NASDAQ', 'sector': 'E-commerce', 'industry': 'Online Retail'},
            {'symbol': 'RELIANCE', 'name': 'Reliance Industries', 'exchange': 'NSE', 'sector': 'Conglomerate', 'industry': 'Diversified'},
            {'symbol': 'TCS', 'name': 'Tata Consultancy Services', 'exchange': 'NSE', 'sector': 'IT Services', 'industry': 'IT Consulting'},
            {'symbol': 'INFY', 'name': 'Infosys Limited', 'exchange': 'NSE', 'sector': 'IT Services', 'industry': 'IT Consulting'},
            {'symbol': 'HDFC', 'name': 'HDFC Bank', 'exchange': 'NSE', 'sector': 'Banking', 'industry': 'Private Banking'},
            {'symbol': 'ICICI', 'name': 'ICICI Bank', 'exchange': 'NSE', 'sector': 'Banking', 'industry': 'Private Banking'},
        ]

        for stock_data in stocks_data:
            stock, created = Stock.objects.get_or_create(
                symbol=stock_data['symbol'],
                defaults=stock_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Created stock: {stock.symbol} - {stock.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'• Stock {stock.symbol} already exists'))

        self.stdout.write(self.style.SUCCESS('\n' + '='*60))
        self.stdout.write(self.style.SUCCESS('Test data creation completed!'))
        self.stdout.write(self.style.SUCCESS('='*60))
        self.stdout.write('\nTest Users Created:')
        self.stdout.write(self.style.SUCCESS('  Admin:    admin / admin123456'))
        self.stdout.write(self.style.SUCCESS('  Maker 1:  maker1 / maker123456'))
        self.stdout.write(self.style.SUCCESS('  Maker 2:  maker2 / maker123456'))
        self.stdout.write(self.style.SUCCESS('  Checker 1: checker1 / checker123456'))
        self.stdout.write(self.style.SUCCESS('  Checker 2: checker2 / checker123456'))
        self.stdout.write(self.style.SUCCESS('  Viewer 1: viewer1 / viewer123456'))
        self.stdout.write('\n' + self.style.WARNING('⚠️  See TEST_USERS.md for complete details'))
        self.stdout.write(self.style.WARNING('⚠️  These are TEST credentials - DO NOT use in production!\n'))
