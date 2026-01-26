import frappe
from frappe import _
import json

@frappe.whitelist(allow_guest=True)
def sync_device(**kwargs):
      """
          API endpoint to sync device data from NuovoPay.
              Called from ERPNext frontend after QR code scan.

                      Expected payload:
                          {
                                  "device_id": "string",
                                          "device_name": "string",
                                                  "customer": "string",
                                                          "customer_name": "string",
                                                                  "sales_invoice": "string",
                                                                          "status": "string"
      }
          """
      try:
                # Get data from request
                data = frappe.request.json if frappe.request.data else kwargs

        if not data:
                      return {
                                        "success": False,
                                        "message": _("No data provided")
                      }

        device_id = data.get("device_id")
        if not device_id:
                      return {
                                        "success": False,
                                        "message": _("Device ID is required")
                      }

        # Check if device already exists
        existing_device = frappe.db.exists("NuovoPay Device", {"device_id": device_id})

        if existing_device:
                      # Update existing device
                      doc = frappe.get_doc("NuovoPay Device", existing_device)
                      doc.device_name = data.get("device_name", doc.device_name)
                      doc.customer = data.get("customer", doc.customer)
                      doc.customer_name = data.get("customer_name", doc.customer_name)
                      doc.sales_invoice = data.get("sales_invoice", doc.sales_invoice)
                      doc.status = data.get("status", doc.status)
                      doc.save(ignore_permissions=True)

            frappe.db.commit()

            return {
                              "success": True,
                              "message": _("Device updated successfully"),
                              "device_name": doc.name
            }
        else:
            # Create new device
              doc = frappe.new_doc("NuovoPay Device")
              doc.device_id = device_id
              doc.device_name = data.get("device_name", "")
              doc.customer = data.get("customer", "")
              doc.customer_name = data.get("customer_name", "")
              doc.sales_invoice = data.get("sales_invoice", "")
              doc.status = data.get("status", "Active")
              doc.insert(ignore_permissions=True)

            frappe.db.commit()

            return {
                              "success": True,
                              "message": _("Device registered successfully"),
                              "device_name": doc.name
            }

    except Exception as e:
        frappe.log_error(message=str(e), title="NuovoPay Device Sync Error")
        return {
                      "success": False,
                      "message": str(e)
        }

@frappe.whitelist()
def get_device_status(device_id):
      """
          Get the current status of a device.
              """
    try:
              device = frappe.db.get_value(
                            "NuovoPay Device",
                            {"device_id": device_id},
                            ["name", "device_id", "device_name", "customer", "status"],
                            as_dict=True
              )

        if device:
                      return {
                                        "success": True,
                                        "device": device
                      }
        else:
            return {
                              "success": False,
                              "message": _("Device not found")
            }
    except Exception as e:
        return {
                      "success": False,
                      "message": str(e)
        }
