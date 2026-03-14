# Email Notifications Setup Guide

## Overview

The Smart Legal Document Manager now supports **email notifications** when significant changes are made to documents. You'll receive notifications directly to your email address!

## 🔧 Setup Steps

### Step 1: Enable Email in `.env` File

Edit `/Users/abhayyadav/Desktop/mikele/.env` and update these settings:

```env
# Email Notifications (optional)
ENABLE_EMAIL_NOTIFICATIONS=True
NOTIFICATION_EMAIL=your-email@gmail.com
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password-here
SMTP_FROM_NAME=Legal Document Manager
```

### Step 2: Get Your Email Credentials

#### **If using Gmail:**

1. **Enable 2-Factor Authentication** (if not already enabled)
   - Go to https://myaccount.google.com/security
   - Enable 2-Step Verification

2. **Create an App Password**
   - Go to https://myaccount.google.com/apppasswords
   - Select "Mail" and "Windows Computer" (or your device)
   - Google will generate a 16-character password
   - Copy this password

3. **Update `.env` file:**
   ```env
   NOTIFICATION_EMAIL=your-email@gmail.com
   SMTP_USERNAME=your-email@gmail.com
   SMTP_PASSWORD=zyxwvutsrqponmlk  # The 16-char password (without spaces)
   ```

#### **If using Outlook/Hotmail:**

```env
NOTIFICATION_EMAIL=your-email@outlook.com
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587
SMTP_USERNAME=your-email@outlook.com
SMTP_PASSWORD=your-password
```

#### **If using corporate email:**

```env
NOTIFICATION_EMAIL=your-email@company.com
SMTP_SERVER=mail.company.com  # Ask your IT team
SMTP_PORT=587
SMTP_USERNAME=your-email@company.com
SMTP_PASSWORD=your-password
```

### Step 3: Restart the Server

```bash
# Stop the current server (Ctrl+C)
# Then restart:
cd /Users/abhayyadav/Desktop/mikele
source venv/bin/activate
python main.py
```

### Step 4: Test Email Notifications

Create a new version of a document with significant changes:

```bash
# Create a document
curl -X POST "http://localhost:8000/api/documents" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Contract",
    "content": "Original content",
    "created_by": "test@example.com"
  }'
# Note the document_id (e.g., 1)

# Create a new version with significant changes
curl -X POST "http://localhost:8000/api/documents/1/versions" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Original content\n\nNew section added\n\nImportant terms updated",
    "created_by": "user@example.com"
  }'
```

**Check your email!** 📧 You should receive an email like:

---

**Subject:** `[Legal Docs] Test Contract Updated (v2)`

**Body:**
```
📝 Legal Document Updated

Document: Test Contract
Document ID: 1
Version: 1 → 2
Modified by: user@example.com
Date & Time: 2026-03-15 14:30:45

Changes Summary:
2 line(s) added
```

---

## ✅ Verification Checklist

- [ ] Updated `.env` with your email
- [ ] Set `ENABLE_EMAIL_NOTIFICATIONS=True`
- [ ] Entered correct SMTP credentials
- [ ] Restarted the server
- [ ] Created a test document
- [ ] Made a significant change
- [ ] Received email notification

## 🐛 Troubleshooting

### Problem: "SMTP Authentication failed"

**Solution:**
- ✓ Double-check your password (no extra spaces)
- ✓ For Gmail, use the 16-char App Password, not your regular password
- ✓ Ensure 2-Factor Authentication is enabled for Gmail
- ✓ Check that SMTP_USERNAME matches NOTIFICATION_EMAIL

**Debug:**
```bash
# Check the server logs for error messages
tail -f server.log
```

### Problem: "Email not received"

**Solution:**
- ✓ Check the console logs - did it say "Email sent successfully"?
- ✓ Check your SPAM/PROMOTIONS folder
- ✓ Verify the email address in NOTIFICATION_EMAIL
- ✓ Ensure the change was marked as "is_significant: true"

### Problem: "Connection timeout"

**Solution:**
- ✓ Check SMTP_SERVER is correct for your email provider
- ✓ Check SMTP_PORT (usually 587 for TLS)
- ✓ Ensure your firewall isn't blocking SMTP
- ✓ Try using a different network

### Problem: "is_significant: false" - No notification sent

**Expected behavior!** The system intentionally doesn't send notifications for:
- Whitespace-only changes
- Very minor edits (<10% change)
- Identical content

**To trigger notification:**
- Make substantial changes (add/remove significant lines)
- Change more than 10% of the content

## 📧 Email Provider SMTP Settings

| Provider | SMTP Server | Port | Notes |
|----------|------------|------|-------|
| Gmail | smtp.gmail.com | 587 | Use App Password, not regular password |
| Outlook | smtp-mail.outlook.com | 587 | Regular password works |
| Hotmail | smtp-mail.outlook.com | 587 | Regular password works |
| Yahoo | smtp.mail.yahoo.com | 587 | Generate app password |
| ProtonMail | smtp.protonmail.com | 587 | Use app-specific password |

## 🔒 Security Best Practices

1. **Never commit `.env` to GitHub**
   - `.env` file already in `.gitignore`

2. **Use App Passwords, not regular passwords**
   - More secure than storing regular password
   - Can be revoked if leaked

3. **Restart after changes**
   - New `.env` settings require server restart

4. **Test in development first**
   - Verify with your email before production

## 🚀 Production Considerations

For production deployment:

1. **Use environment variables**
   ```bash
   export ENABLE_EMAIL_NOTIFICATIONS=True
   export NOTIFICATION_EMAIL=legal@company.com
   export SMTP_USERNAME=noreply@company.com
   export SMTP_PASSWORD=<secure-password>
   python main.py
   ```

2. **Use Docker secrets** (if using Docker)
   ```dockerfile
   ENV ENABLE_EMAIL_NOTIFICATIONS=True
   ```

3. **Consider email service alternatives:**
   - SendGrid (more reliable, better deliverability)
   - AWS SES (integrates with AWS)
   - Mailgun (high volume emails)

## 📝 Current Configuration

Your `.env` file should look like:

```env
# Smart Legal Document Manager - Environment Configuration

# Database Connection
DATABASE_URL=sqlite:///./legal_docs.db

# API Configuration
DEBUG=True
LOG_LEVEL=INFO

# Email Notifications (optional)
ENABLE_EMAIL_NOTIFICATIONS=True
NOTIFICATION_EMAIL=your-email@gmail.com
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password-here
SMTP_FROM_NAME=Legal Document Manager

# Diff Engine Thresholds
SIMILARITY_THRESHOLD_MINOR=0.95
SIMILARITY_THRESHOLD_MODERATE=0.80
```

## ❓ FAQ

**Q: Will I get notified for every change?**
A: Only for significant changes. Whitespace-only edits don't trigger notifications.

**Q: Can I change the notification email?**
A: Yes, just update `NOTIFICATION_EMAIL` in `.env` and restart the server.

**Q: Can I notify multiple people?**
A: Currently supports one email. To notify multiple: extend `notification_service.py` to send to multiple recipients.

**Q: What if SMTP fails temporarily?**
A: The error is logged, but the API request succeeds. The notification is missed, but the document version is saved.

---

**Need help? Check the server logs with:** `tail -f server.log`
