# Trade Management System

A comprehensive Django-based Trade Management System for stock trading with Role-Based Access Control (RBAC) and Maker-Checker workflow.

## Features

### Core Features
- **Order Management**: Create, track, and manage stock orders with multiple order types (Market, Limit, Stop Loss)
- **Portfolio Tracking**: Monitor holdings, positions, and transactions across multiple portfolios
- **Reporting**: Generate various reports for analysis and compliance
- **Role-Based Access Control**: Implements Maker-Checker workflow with four user roles

### User Roles
1. **Admin**: Full system access
2. **Maker**: Create and submit orders for approval
3. **Checker**: Approve or reject orders created by Makers
4. **Viewer**: Read-only access to reports and portfolios

### Key Design Patterns
- **MVT (Model-View-Template)**: Django's built-in pattern
- **State Pattern**: Order lifecycle management (Draft → Pending → Approved → Executed)
- **Maker-Checker Pattern**: Dual authorization for order approval
- **Audit Trail**: Complete tracking of all user actions
- **Repository Pattern**: Clean data access layer

## Technology Stack

- **Framework**: Django 5.2.9
- **Database**: SQLite (development) / PostgreSQL (production ready)
- **Frontend**: Bootstrap 5.3.0
- **Icons**: Bootstrap Icons
- **Forms**: Django Crispy Forms with Bootstrap 5
- **API**: Django REST Framework (ready for API expansion)

## Installation

### Prerequisites
- Python 3.11+
- pip
- virtualenv (recommended)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Trade_Management
   ```

2. **Create and activate virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Application: http://localhost:8000/
   - Admin Panel: http://localhost:8000/admin/

## Project Structure

```
Trade_Management/
├── accounts/           # User authentication and authorization
│   ├── models.py      # Custom User model with roles, AuditLog
│   ├── views.py       # Registration, login, dashboard
│   └── forms.py       # User registration form
├── orders/            # Order management module
│   ├── models.py      # Stock, Order, Trade models
│   ├── views.py       # Order CRUD, approval workflow
│   └── forms.py       # Order creation and approval forms
├── portfolio/         # Portfolio tracking
│   ├── models.py      # Portfolio, Holding, Position, Transaction
│   ├── views.py       # Portfolio management
│   └── forms.py       # Portfolio forms
├── reporting/         # Report generation
│   ├── models.py      # Report model
│   └── views.py       # Report views
├── templates/         # HTML templates
│   ├── base.html      # Base template with Bootstrap 5
│   ├── dashboard.html # Main dashboard
│   ├── orders/        # Order templates
│   ├── portfolio/     # Portfolio templates
│   └── reporting/     # Reporting templates
├── static/            # Static files
│   ├── css/           # Custom CSS
│   ├── js/            # JavaScript files
│   └── images/        # Image assets
└── media/             # User uploaded files
```

## Database Models

### Core Models

**User** (Custom)
- Role-based permissions (Admin, Maker, Checker, Viewer)
- Employee information
- Department tracking

**Stock**
- Stock symbol, name, exchange
- Sector and industry classification
- Market capitalization

**Order**
- Order types: Market, Limit, Stop Loss, Stop Loss Limit
- Order states: Draft, Pending Approval, Approved, Rejected, Submitted, Filled, Cancelled
- Maker-Checker workflow support
- Complete audit trail

**Portfolio**
- Multi-portfolio support per user
- Real-time P&L calculation
- Cash and holdings tracking

**Holding**
- Current stock positions
- Average buy price tracking
- Unrealized P&L calculation

**Transaction**
- Complete transaction history
- Multiple transaction types (Deposit, Withdrawal, Buy, Sell, Dividend, etc.)

**Report**
- Multiple report types (Portfolio Summary, Trade History, P&L, Tax Reports, etc.)
- Asynchronous report generation support

**AuditLog**
- Complete audit trail of all actions
- IP address and user agent tracking
- JSON field for change tracking

## Usage

### Creating an Order (Maker)

1. Navigate to **Orders → Create Order**
2. Select stock, order type, and enter details
3. Submit for approval
4. Order moves to "Pending Approval" status

### Approving an Order (Checker)

1. Navigate to **Orders → Pending Approval**
2. Review order details
3. Approve or reject with reason
4. System enforces Maker-Checker separation (cannot approve own orders)

### Managing Portfolio

1. Navigate to **Portfolio → Create Portfolio**
2. Set initial capital
3. View holdings, positions, and transactions
4. Track real-time P&L

### Viewing Reports

1. Navigate to **Reports**
2. View generated reports
3. Download available reports

## Security Features

- Role-based access control (RBAC)
- Maker-Checker workflow prevents single-person authorization
- Complete audit trail for compliance
- Permission-based view access
- CSRF protection
- SQL injection protection (ORM)

## Development

### Adding New Stock Data

Use Django admin panel:
1. Go to http://localhost:8000/admin/
2. Navigate to Orders → Stocks
3. Add stock symbols with details

### Creating Test Users

```python
from accounts.models import User

# Create Maker
maker = User.objects.create_user(
    username='maker1',
    email='maker@example.com',
    password='password123',
    role=User.Role.MAKER
)

# Create Checker
checker = User.objects.create_user(
    username='checker1',
    email='checker@example.com',
    password='password123',
    role=User.Role.CHECKER
)
```

## Future Enhancements

- Real-time market data integration
- Advanced charting and analytics
- Email notifications for order approvals
- Multi-level approval workflow
- Integration with broker APIs
- Mobile application
- Advanced reporting with PDF/Excel export
- Risk management module
- Algorithmic trading support

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License.

## Contact

Project Link: [https://github.com/yourusername/Trade_Management](https://github.com/yourusername/Trade_Management)

## Acknowledgments

- Django Framework
- Bootstrap 5
- Bootstrap Icons
- Django Crispy Forms
