# Copyright (c) 2024, KaydTech Solutions and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class NuovoPayDevice(Document):
      def before_save(self):
                # Fetch customer name if customer is set
                if self.customer and not self.customer_name:
                              self.customer_name = frappe.db.get_value("Customer", self.customer, "customer_name")

                # Set QR code HTML if URL is provided
                if self.qr_code_url:
                              self.qr_code_html = f'<img src="{self.qr_code_url}" style="max-width: 200px; max-height: 200px;" />'

            def validate(self):
                      if not self.device_id:
                                    frappe.throw("Device ID is required")
