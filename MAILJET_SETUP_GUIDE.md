# Mailjet Setup Guide for BedsideBot

## Step 1: Create Mailjet Account

1. Go to [https://www.mailjet.com](https://www.mailjet.com)
2. Click "Sign Up Free"
3. Enter your details:
   - Email: rahulspharande28@gmail.com
   - Password: Create a strong password
   - Company: BedsideBot Healthcare
4. Verify your email address

## Step 2: Get API Keys

1. After login, go to **Account Settings** → **API Keys**
2. You'll see:
   - **API Key** (Public Key)
   - **Secret Key** (Private Key)
3. Copy both keys

## Step 3: Configure Domain (Optional but Recommended)

1. Go to **Account Settings** → **Sender Domains**
2. Add your domain or use Gmail:
   - For Gmail: Use `rahulspharande28@gmail.com`
   - For custom domain: Add your domain and verify

## Step 4: Update BedsideBot Configuration

Update your `.env` file:

```env
# Email Service Selection
EMAIL_SERVICE=mailjet

# Mailjet Configuration
MAILJET_API_KEY=your_actual_api_key_here
MAILJET_SECRET_KEY=your_actual_secret_key_here
MAILJET_FROM_EMAIL=rahulspharande28@gmail.com
MAILJET_FROM_NAME=BedsideBot Healthcare System
```

## Step 5: Test Email Service

Run the test script:
```bash
python test_mailjet.py
```

## Benefits of Mailjet:

✅ **Automatic Email Delivery** - No manual updates needed
✅ **Professional Delivery** - High deliverability rates
✅ **No Gmail Limits** - Send unlimited emails
✅ **Real-time Tracking** - See email delivery status
✅ **Production Ready** - Reliable for business use

## How It Works:

1. **Hospital Registration** → Email sent to hospital admin automatically
2. **Staff Registration** → Email sent to each nurse's email automatically  
3. **Patient Registration** → Email sent to hospital admin automatically
4. **Caregiver Registration** → Email sent to hospital admin automatically

**No manual intervention required!** Just enter real email addresses in the forms.