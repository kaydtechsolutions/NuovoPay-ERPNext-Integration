# NuovoPay Integration for ERPNext

A custom Frappe app that integrates NuovoPay device management and Golis payment gateway with ERPNext.

## Features

- Device enrollment via QR code scanning
- - Device sync and management
  - - Payment gateway integration (queryBillInfo / payBillNotification)
    - - Sales Invoice payment processing
     
      - ## Installation
     
      - ### Via Frappe Cloud
     
      - 1. Go to your Frappe Cloud dashboard
        2. 2. Navigate to your site settings
           3. 3. Add this app from the GitHub repository: `https://github.com/kaydtechsolutions/NuovoPay-Integration`
             
              4. ### Via Bench (Manual)
             
              5. ```bash
                 bench get-app https://github.com/kaydtechsolutions/NuovoPay-Integration.git
                 bench --site your-site.local install-app nuovopay_integration
                 ```

                 ## API Endpoints

                 ### Device Sync
                 - `POST /api/method/nuovopay_integration.api.device_sync.sync_device`
                
                 - ### Payment Gateway
                 - - `POST /api/method/nuovopay_integration.api.payment_gateway.query_bill_info`
                   - - `POST /api/method/nuovopay_integration.api.payment_gateway.pay_bill_notification`
                    
                     - ## Configuration
                    
                     - 1. Go to NuovoPay Settings in ERPNext
                       2. 2. Configure your Partner Code and API credentials
                          3. 3. Set up the default QR code URL
                            
                             4. ## License
                            
                             5. MIT
