# Cedar Ridge Sourdough - Bakery Manager Quick Start Guide

## 🚀 Getting Started

The Cedar Ridge Sourdough Bakery Manager is now configured and ready to use! Here's how to get started:

## Quick Commands

### 1. Check Daily Status
```python
quick_status()  # Get quick overview of bakery status
```

### 2. Manage Orders
```python
check_today_orders()  # View today's orders

# Add new order
add_order("Customer Name", {"country_sourdough": 2}, "2026-02-15", "customer@email.com", "Pickup at 10AM")

update_order_status("ORDER_ID", "ready")  # Update order status
```

### 3. Monitor Inventory
```python
check_inventory()  # Check current inventory levels

# Update inventory (negative for usage, positive for restock)
update_inventory("flour_all_purpose", -25000, "Used for today's production")
update_inventory("bread_bags", 100, "New shipment arrived")
```

### 4. Social Media Management
```python
check_weekly_schedule()  # View scheduled posts
auto_schedule_week()  # Auto-schedule weekly content
generate_daily_bread_post("Country Sourdough")  # Generate content
```

### 5. Customer Support
```python
answer_customer_question("How long does your bread stay fresh?", "customer@email.com")
check_faq_stats()  # View FAQ performance
```

### 6. Daily Operations
```python
daily_summary()  # Get comprehensive daily summary
production_checklist()  # Get production checklist
operational_readiness()  # Check if ready for operations
```

## Daily Workflow Example

### Morning (6:00 AM)
```python
operational_readiness()  # Check if ready for the day
check_today_orders()  # Review today's orders
production_checklist()  # Get production checklist
check_inventory()  # Check inventory levels
```

### Mid-day (12:00 PM)
```python
daily_summary()  # Check progress
update_inventory("flour_all_purpose", -15000, "Morning production complete")
update_order_status("CR20260214001", "baking")
```

### End of Day (2:00 PM)
```python
update_inventory("bread_bags", -25, "Daily packaging usage")
update_order_status("CR20260214001", "ready")
log_activity("Daily production complete", "50 loaves baked, all orders fulfilled")
```

## Data Files

The system creates and maintains these data files:
- `data/orders.json` - Order database
- `data/inventory.json` - Current inventory levels
- `data/inventory_log.json` - Inventory transaction history
- `data/social_schedule.json` - Scheduled social media posts
- `data/faq_database.json` - FAQ database
- `data/faq_responses.json` - Customer interaction history
- `data/daily_logs.json` - Daily activity logs

## Help & Support

Type `bakery_help()` for complete command reference.

## Optimization Tips

1. **Check operational readiness first thing each morning**
2. **Update inventory after each production batch**
3. **Review daily summary at lunch to adjust afternoon plans**
4. **Log all significant activities for tracking**
5. **Monitor FAQ responses to improve customer service**
6. **Use auto-scheduling for consistent social media presence**

Your bakery manager is now ready to streamline your daily operations! 🍞