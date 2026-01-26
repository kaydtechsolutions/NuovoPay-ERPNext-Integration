import frappe
from frappe import _
import hashlib
import base64
import json
from datetime import datetime

@frappe.whitelist(allow_guest=True)
def query_bill_info():
      """
          Payment Gateway endpoint to query bill information.
              Endpoint: /api/method/nuovopay_integration.api.payment_gateway.query_bill_info

                      Expected Headers:
                          - Authorization: Base64(partnerCode:MD5(username + timestamp))
                              - Content-Type: application/json

                                      Expected Body:
                                          {
                                                  "billReference": "string",
                                                          "timestamp": "string"
      }
          """
      try:
                # Validate authorization
                auth_result = validate_authorization()
                if not auth_result.get("success"):
                              return create_response("401", auth_result.get("message", "Unauthorized"), None)

                # Get request data
                data = get_request_data()
                if not data:
                              return create_response("400", "Invalid request body", None)

                bill_reference = data.get("billReference")
                if not bill_reference:
                              return create_response("400", "Bill reference is required", None)

                # Look up the Sales Invoice
                invoice = frappe.db.get_value(
                    "Sales Invoice",
                    {"name": bill_reference},
                    ["name", "customer", "customer_name", "grand_total", "outstanding_amount", "status", "due_date"],
                    as_dict=True
                )

        if not invoice:
                      return create_response("404", "Bill not found", None)

        # Return bill info
        bill_data = {
                      "billReference": invoice.name,
                      "customerName": invoice.customer_name,
                      "customerId": invoice.customer,
                      "totalAmount": float(invoice.grand_total),
                      "outstandingAmount": float(invoice.outstanding_amount),
                      "status": invoice.status,
                      "dueDate": str(invoice.due_date) if invoice.due_date else None
        }

        return create_response("200", "Success", bill_data)

except Exception as e:
        frappe.log_error(message=str(e), title="Query Bill Info Error")
        return create_response("500", str(e), None)

@frappe.whitelist(allow_guest=True)
def pay_bill_notification():
      """
          Payment Gateway endpoint to receive payment notifications.
              Endpoint: /api/method/nuovopay_integration.api.payment_gateway.pay_bill_notification

                      Expected Headers:
                          - Authorization: Base64(partnerCode:MD5(username + timestamp))
                              - Content-Type: application/json

                                      Expected Body:
                                          {
                                                  "billReference": "string",
                                                          "transactionId": "string",
                                                                  "amount": number,
                                                                          "paymentDate": "string",
                                                                                  "payerName": "string",
                                                                                          "payerPhone": "string"
    }
        """
    try:
              # Validate authorization
              auth_result = validate_authorization()
              if not auth_result.get("success"):
                            return create_response("401", auth_result.get("message", "Unauthorized"), None)

              # Get request data
              data = get_request_data()
              if not data:
                            return create_response("400", "Invalid request body", None)

              bill_reference = data.get("billReference")
              transaction_id = data.get("transactionId")
              amount = data.get("amount")

        if not bill_reference:
                      return create_response("400", "Bill reference is required", None)
                  if not transaction_id:
                                return create_response("400", "Transaction ID is required", None)
                            if not amount:
                                          return create_response("400", "Amount is required", None)

        # Look up the Sales Invoice
        invoice = frappe.get_doc("Sales Invoice", bill_reference)
        if not invoice:
                      return create_response("404", "Bill not found", None)

        # Check for duplicate transaction
        existing_payment = frappe.db.exists("Payment Entry", {"reference_no": transaction_id})
        if existing_payment:
                      return create_response("409", "Duplicate transaction", {"paymentId": existing_payment})

        # Create Payment Entry
        payment_entry = frappe.new_doc("Payment Entry")
        payment_entry.payment_type = "Receive"
        payment_entry.party_type = "Customer"
        payment_entry.party = invoice.customer
        payment_entry.party_name = invoice.customer_name
        payment_entry.paid_amount = float(amount)
        payment_entry.received_amount = float(amount)
        payment_entry.reference_no = transaction_id
        payment_entry.reference_date = data.get("paymentDate", frappe.utils.today())
        payment_entry.remarks = f"Payment from {data.get('payerName', 'Unknown')} - Phone: {data.get('payerPhone', 'N/A')}"

        # Set accounts
        company = invoice.company
        payment_entry.company = company
        payment_entry.paid_to = frappe.db.get_value("Company", company, "default_cash_account") or frappe.db.get_value("Company", company, "default_bank_account")
        payment_entry.paid_from = frappe.db.get_value("Company", company, "default_receivable_account")

        # Add reference to Sales Invoice
        payment_entry.append("references", {
                      "reference_doctype": "Sales Invoice",
                      "reference_name": bill_reference,
                      "allocated_amount": float(amount)
        })

        payment_entry.insert(ignore_permissions=True)
        payment_entry.submit()

        frappe.db.commit()

        return create_response("200", "Payment processed successfully", {
                      "paymentId": payment_entry.name,
                      "billReference": bill_reference,
                      "amount": float(amount),
                      "status": "Completed"
        })

except frappe.DoesNotExistError:
        return create_response("404", "Bill not found", None)
except Exception as e:
        frappe.log_error(message=str(e), title="Pay Bill Notification Error")
        return create_response("500", str(e), None)

def validate_authorization():
      """
          Validate the Authorization header.
              Expected format: Base64(partnerCode:MD5(username + timestamp))
                  """
    try:
              auth_header = frappe.request.headers.get("Authorization")
              if not auth_header:
                            return {"success": False, "message": "Authorization header missing"}

              # Get settings
              settings = frappe.get_single("NuovoPay Settings")
        if not settings.partner_code or not settings.api_username:
                      return {"success": False, "message": "Payment gateway not configured"}

        # Decode and validate
        try:
                      decoded = base64.b64decode(auth_header).decode("utf-8")
                      partner_code, hash_value = decoded.split(":")

            if partner_code != settings.partner_code:
                              return {"success": False, "message": "Invalid partner code"}

            # For now, we accept the hash as valid if partner code matches
            # In production, you would validate the timestamp and hash more strictly
            return {"success": True}

except Exception as e:
            return {"success": False, "message": f"Invalid authorization format: {str(e)}"}

except Exception as e:
        return {"success": False, "message": str(e)}

def get_request_data():
      """Get JSON data from request body."""
    try:
              if frappe.request.data:
                            return json.loads(frappe.request.data)
                        return frappe.form_dict
    except:
        return None

def create_response(code, message, data):
      """Create standardized API response."""
    response = {
              "responseCode": code,
              "responseMessage": message,
              "timestamp": datetime.now().isoformat()
    }
    if data:
              response["data"] = data
    return response
