# Quick Email Setup Reference

## ⚡ 30-Second Setup

### 1️⃣ Get Gmail App Password
Go to: https://myaccount.google.com/apppasswords
- Select "Mail" + "Windows Computer"
- Copy the 16-character password

### 2️⃣ Update `.env`
```bash
# In /Users/abhayyadav/Desktop/mikele/.env

ENABLE_EMAIL_NOTIFICATIONS=True
NOTIFICATION_EMAIL=your-email@gmail.com
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=zyxwvutsrqponmlk
```

### 3️⃣ Restart Server
```bash
cd /Users/abhayyadav/Desktop/mikele
source venv/bin/activate
python main.py
```

### 4️⃣ Test It
```bash
# Create document
curl -X POST "http://localhost:8000/api/documents" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test", "content": "Content", "created_by": "user@test.com"}'

# Update it (replace 1 with your document_id)
curl -X POST "http://localhost:8000/api/documents/1/versions" \
  -H "Content-Type: application/json" \
  -d '{"content": "Content\n\nNew section here", "created_by": "user@test.com"}'

# Check your email! 📧
```

---

## 📧 Common Providers

### Gmail
```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=<16-char-app-password>
```

### Outlook/Hotmail
```env
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587
SMTP_USERNAME=your-email@outlook.com
SMTP_PASSWORD=your-password
```

### Corporate Email
```env
SMTP_SERVER=mail.yourcompany.com
SMTP_PORT=587
SMTP_USERNAME=your-email@company.com
SMTP_PASSWORD=your-password
```

---

## 🧪 Test Commands

```bash
# 1. Create document
curl -X POST "http://localhost:8000/api/documents" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Contract",
    "content": "Original text",
    "created_by": "lawyer@firm.com"
  }' | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])"

# Save the ID (e.g., 1)

# 2. Update document (use ID from above)
curl -X POST "http://localhost:8000/api/documents/1/versions" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Original text\n\nNew clause added\n\nTerms modified",
    "created_by": "lawyer2@firm.com"
  }'

# 3. Check server output
# Should see: "✉️ Email sent successfully to your-email@gmail.com"

# 4. Check your inbox! 📧
```

---

## ✅ Verification

**Server logs should show:**
```
NOTIFICATION: 📝 Legal Document Updated
Document: Contract (ID: 1)
Version: 1 → 2
...
✉️ Email sent successfully to your-email@gmail.com
```

**Your email should show:**
- **From:** Legal Document Manager <your-email@gmail.com>
- **Subject:** [Legal Docs] Contract Updated (v2)
- **Body:** HTML formatted with changes summary

---

## 🔗 Links

- Gmail App Passwords: https://myaccount.google.com/apppasswords
- Gmail Security: https://myaccount.google.com/security
- Outlook Support: https://support.microsoft.com/en-us
- Full Guide: See `EMAIL_SETUP.md` for detailed instructions

---

**Questions? Check the server logs for error messages!**
