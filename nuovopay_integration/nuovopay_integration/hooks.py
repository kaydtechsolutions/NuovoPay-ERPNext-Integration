app_name = "nuovopay_integration"
app_title = "NuovoPay Integration"
app_publisher = "KaydTech Solutions"
app_description = "NuovoPay Integration for ERPNext"
app_email = "info@kaydtechsolutions.com"
app_license = "MIT"

# Apps
required_apps = ["frappe", "erpnext"]

# Website
website_route_rules = [
    {"from_route": "/api/queryBillInfo", "to_route": "nuovopay_integration.api.payment_gateway.query_bill_info"},
    {"from_route": "/api/payBillNotification", "to_route": "nuovopay_integration.api.payment_gateway.pay_bill_notification"},
]

# Fixtures
fixtures = []

# Doc Events
doc_events = {}

# Scheduled Tasks
scheduler_events = {}

# API Whitelist
# These methods can be called from external systems
override_whitelisted_methods = {
    "nuovopay_integration.api.device_sync.sync_device": "nuovopay_integration.api.device_sync.sync_device",
    "nuovopay_integration.api.payment_gateway.query_bill_info": "nuovopay_integration.api.payment_gateway.query_bill_info",
    "nuovopay_integration.api.payment_gateway.pay_bill_notification": "nuovopay_integration.api.payment_gateway.pay_bill_notification",
}
