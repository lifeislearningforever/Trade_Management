# Testing Guide - Trade Management System

## Quick Start

### 1. Start the Development Server

```bash
source venv/bin/activate
python manage.py runserver
```

The application will be available at:
- **Main Application**: http://localhost:8000/
- **Admin Panel**: http://localhost:8000/admin/

### 2. Test Users (See TEST_USERS.md for complete details)

| Username | Password | Role | Purpose |
|----------|----------|------|---------|
| admin | admin123456 | ADMIN | Full system access |
| maker1 | maker123456 | MAKER | Create orders |
| maker2 | maker123456 | MAKER | Create orders |
| checker1 | checker123456 | CHECKER | Approve orders |
| checker2 | checker123456 | CHECKER | Approve orders |
| viewer1 | viewer123456 | VIEWER | View reports only |

---

## Test Scenarios

### Scenario 1: Complete Maker-Checker Workflow ✅

**Objective**: Test the complete order creation and approval process

#### Steps:

1. **Login as Maker (maker1)**
   - URL: http://localhost:8000/login/
   - Username: `maker1`
   - Password: `maker123456`

2. **Create an Order**
   - Navigate to: Orders → Create Order
   - Fill in the form:
     - Stock: Select `AAPL` (Apple Inc.)
     - Order Type: `LIMIT`
     - Order Side: `BUY`
     - Quantity: `100`
     - Price: `150.00`
     - Notes: `Test order for AAPL`
   - Click "Create Order"
   - **Expected Result**: Order created with status "Pending Approval"
   - Note the Order ID (e.g., ORD-XXXXXXXXXXXX)

3. **Logout and Login as Checker (checker1)**
   - Logout from maker1
   - Login with username: `checker1`, password: `checker123456`

4. **View Pending Orders**
   - Navigate to: Orders → Pending Approval
   - **Expected Result**: See the order created by maker1

5. **Approve the Order**
   - Click "Review" button on the order
   - Review order details
   - Select "Approve"
   - Click "Submit Decision"
   - **Expected Result**:
     - Order status changes to "Approved"
     - Success message displayed
     - Order removed from pending list

6. **Verify as Maker**
   - Logout and login back as `maker1`
   - Navigate to: Orders → My Orders
   - **Expected Result**: Order shows status "Approved" with checker1 as approver

---

### Scenario 2: Self-Approval Prevention ❌

**Objective**: Verify that users cannot approve their own orders

#### Steps:

1. **Login as Admin (who can both create and approve)**
   - Username: `admin`
   - Password: `admin123456`

2. **Create an Order**
   - Navigate to: Orders → Create Order
   - Create any order (e.g., MSFT, Market, Buy, 50 shares)
   - Order is created with "Pending Approval" status

3. **Try to Approve Own Order**
   - Navigate to: Orders → Pending Approval
   - Click "Review" on your own order
   - **Expected Result**:
     - Error message: "You cannot approve your own order!"
     - Redirected back to pending list
     - Order remains unapproved

4. **Verify with Different User**
   - Logout and login as `checker1`
   - Navigate to: Orders → Pending Approval
   - **Expected Result**: Can successfully approve admin's order

---

### Scenario 3: Role-Based Access Control 🔒

**Objective**: Test that role permissions are enforced correctly

#### Test 3A: Viewer Permissions

1. **Login as Viewer**
   - Username: `viewer1`
   - Password: `viewer123456`

2. **Navigation Check**
   - **Expected Available**: Dashboard, Portfolio, Reports
   - **Expected Hidden**: Orders menu (Create Order, My Orders, Pending Approval)

3. **Try Direct URL Access**
   - Try to access: http://localhost:8000/orders/create/
   - **Expected Result**: "Permission Denied" error

4. **Verify Read Access**
   - Navigate to: Reports
   - **Expected Result**: Can view reports
   - Navigate to: Portfolio
   - **Expected Result**: Can view portfolios

#### Test 3B: Maker Permissions

1. **Login as Maker (maker1)**
   - **Expected Available**: Dashboard, Orders (Create, My Orders), Portfolio

2. **Try Approval URL**
   - Try to access: http://localhost:8000/orders/pending-approval/
   - **Expected Result**: "Permission Denied" error

#### Test 3C: Checker Permissions

1. **Login as Checker (checker1)**
   - **Expected Available**: Dashboard, Pending Approval, Portfolio, Reports
   - **Expected NOT Available**: Create Order button (Checkers can't create)

---

### Scenario 4: Order Cancellation 🚫

**Objective**: Test order cancellation functionality

1. **Login as Maker (maker2)**
   - Create a new order (any stock, any type)

2. **Cancel Order**
   - Go to: Orders → My Orders
   - Click the order to view details
   - Click "Cancel Order" button
   - Confirm cancellation
   - **Expected Result**:
     - Order status changes to "Cancelled"
     - Success message displayed

3. **Try to Cancel Approved Order**
   - Create another order
   - Have checker1 approve it
   - Try to cancel the approved order
   - **Expected Result**: Can still cancel (before execution)

4. **Try to Cancel Rejected Order**
   - Create an order
   - Have checker reject it
   - Try to cancel
   - **Expected Result**: Cannot cancel (already rejected)

---

### Scenario 5: Portfolio Management 💼

**Objective**: Test portfolio creation and tracking

1. **Login as Any User (e.g., maker1)**

2. **Create Portfolio**
   - Navigate to: Portfolio → Create Portfolio (if button visible)
   - Or access: http://localhost:8000/portfolio/create/
   - Fill in:
     - Name: `My Trading Portfolio`
     - Description: `Test portfolio for trading`
     - Initial Capital: `100000.00`
   - Click "Create Portfolio"
   - **Expected Result**:
     - Portfolio created successfully
     - Current Cash = Initial Capital
     - Total P&L = $0.00

3. **View Portfolio Details**
   - Click "View Details" on the portfolio
   - **Expected Result**:
     - Shows portfolio summary
     - No holdings (empty)
     - No transactions yet

---

### Scenario 6: Order Rejection ❌

**Objective**: Test order rejection workflow

1. **Login as Maker (maker1)**
   - Create a new order (e.g., TSLA, Limit, Sell, 50, $200)

2. **Login as Checker (checker2)**
   - Navigate to: Orders → Pending Approval
   - Click "Review" on the order

3. **Reject Order**
   - Select "Reject"
   - Enter rejection reason: `Price is too low for current market conditions`
   - Click "Submit Decision"
   - **Expected Result**:
     - Order status changes to "Rejected"
     - Rejection reason is saved

4. **Verify as Maker**
   - Login as `maker1`
   - View order details
   - **Expected Result**:
     - Status shows "Rejected"
     - Rejection reason is visible
     - Rejected by checker2

---

### Scenario 7: Multiple Order Types 📋

**Objective**: Test different order types

1. **Market Order**
   - Login as `maker1`
   - Create order: GOOGL, Market, Buy, 25
   - **Expected**: No price required

2. **Limit Order**
   - Create order: AMZN, Limit, Buy, 10, Price: $3000
   - **Expected**: Price field is required

3. **Stop Loss Order**
   - Create order: RELIANCE, Stop Loss, Sell, 100, Stop Price: $2500
   - **Expected**: Stop price is required

4. **Stop Loss Limit Order**
   - Create order: TCS, Stop Loss Limit, Buy, 50, Price: $3500, Stop Price: $3450
   - **Expected**: Both price and stop price required

---

### Scenario 8: Dashboard Statistics 📊

**Objective**: Verify dashboard displays correct data

1. **Login as Maker (maker1)**
   - Create 3-4 orders
   - **Expected Dashboard Stats**:
     - My Orders count increases
     - Pending Orders count shows pending orders

2. **Login as Checker (checker1)**
   - **Expected Dashboard Stats**:
     - Awaiting Approval count shows all pending orders

3. **Approve/Reject Orders**
   - Approve 2 orders, reject 1
   - **Expected**: Counts update in real-time on dashboard

4. **Check Recent Orders Table**
   - **Expected**: Shows last 10 orders with correct status badges

---

### Scenario 9: Admin Panel Testing 🔧

**Objective**: Test Django admin functionality

1. **Access Admin Panel**
   - URL: http://localhost:8000/admin/
   - Login with: `admin` / `admin123456`

2. **Navigate Through Models**
   - Check: Users, Stocks, Orders, Trades, Portfolios, Holdings, Reports
   - **Expected**: All models visible and accessible

3. **Edit User Roles**
   - Go to: Accounts → Users
   - Edit `maker1`
   - Change role to different value
   - Save
   - Login as maker1 and verify permissions changed

4. **Add Stock Data**
   - Go to: Orders → Stocks
   - Add new stock (e.g., NFLX, Netflix)
   - **Expected**: Available in order creation form

5. **View Audit Logs**
   - Go to: Accounts → Audit Logs
   - **Expected**: Shows all user actions (if audit logging is enabled)

---

## Expected Behaviors Summary

### ✅ Should Work

- [x] Makers can create orders
- [x] Checkers can approve/reject orders
- [x] Viewers can only view reports
- [x] Users cannot approve their own orders
- [x] Order status changes correctly through workflow
- [x] Dashboard shows role-specific statistics
- [x] Portfolio P&L calculations
- [x] Order cancellation for valid states
- [x] Multiple order types with validation
- [x] Role-based menu visibility

### ❌ Should NOT Work (Security Features)

- [x] Viewers cannot create orders (Permission Denied)
- [x] Makers cannot access approval page (Permission Denied)
- [x] Users cannot approve own orders (Blocked with error)
- [x] Cannot cancel rejected/filled orders
- [x] Cannot access other users' data directly

---

## Common Issues & Solutions

### Issue 1: "Permission Denied" Error
**Cause**: User doesn't have required role
**Solution**: Check user role matches the required permission

### Issue 2: Cannot Approve Order
**Cause**: Trying to approve own order
**Solution**: Use different user account (Checker role)

### Issue 3: Stock Not Available
**Cause**: Stock not in database
**Solution**: Add via admin panel or run `python manage.py create_test_users` again

### Issue 4: Dashboard Empty
**Cause**: No orders created yet
**Solution**: Create some test orders using Maker accounts

---

## Performance Testing

### Load Test: Create Multiple Orders

```python
# Run in Django shell: python manage.py shell
from accounts.models import User
from orders.models import Order, Stock
from decimal import Decimal

maker = User.objects.get(username='maker1')
stock = Stock.objects.get(symbol='AAPL')

# Create 50 orders
for i in range(50):
    Order.objects.create(
        stock=stock,
        order_type='LIMIT',
        order_side='BUY',
        quantity=10 + i,
        price=Decimal('150.00'),
        created_by=maker,
        status='PENDING_APPROVAL'
    )
```

**Expected**: Dashboard and lists should load quickly even with many orders

---

## Next Steps for Production

1. **Security Hardening**
   - [ ] Change SECRET_KEY
   - [ ] Set DEBUG = False
   - [ ] Configure ALLOWED_HOSTS
   - [ ] Use strong passwords
   - [ ] Enable HTTPS

2. **Database**
   - [ ] Migrate to PostgreSQL
   - [ ] Set up database backups
   - [ ] Configure connection pooling

3. **Monitoring**
   - [ ] Add logging configuration
   - [ ] Set up error tracking (Sentry)
   - [ ] Configure performance monitoring

4. **Additional Features**
   - [ ] Email notifications
   - [ ] Real-time market data
   - [ ] Advanced reporting
   - [ ] Broker API integration

---

**Test Date**: 2025-12-12
**Version**: 1.0
**Status**: Ready for Testing
