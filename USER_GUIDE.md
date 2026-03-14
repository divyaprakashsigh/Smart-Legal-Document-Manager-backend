# Smart Legal Document Manager - User Guide

## Quick Reference

| What | Command | Purpose |
|------|---------|---------|
| Start Server | `python main.py` | Launch API at `http://localhost:8000` |
| View Docs | Open browser to `http://localhost:8000/docs` | Interactive Swagger UI |
| Run Tests | `bash test_api.sh` | Quick validation of all features |
| Full Tests | `pytest tests/test_api.py -v` | Comprehensive test suite |

## 1️⃣ Feature: Create a Document

**What it does:** Creates a new legal document with initial content. This becomes version 1, which is immutable.

**API Endpoint:**
```
POST /api/documents
```

**Request:**
```bash
curl -X POST "http://localhost:8000/api/documents" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Service Agreement v1",
    "content": "This is a service agreement.\n\nTerms:\n1. Services will be provided\n2. Payment terms are Net 30",
    "created_by": "lawyer_alice@firm.com"
  }'
```

**Response (201 Created):**
```json
{
  "id": 1,
  "title": "Service Agreement v1",
  "created_at": "2026-03-15T10:00:00",
  "updated_at": "2026-03-15T10:00:00",
  "created_by": "lawyer_alice@firm.com",
  "versions": [
    {
      "id": 1,
      "document_id": 1,
      "version_number": 1,
      "created_at": "2026-03-15T10:00:00",
      "created_by": "lawyer_alice@firm.com",
      "change_summary": "Initial version",
      "is_significant": true
    }
  ]
}
```

**Key Points:**
- ✅ Original content is now stored immutably
- ✅ Version 1 is created automatically
- ✅ Any future changes will create version 2, 3, etc. without affecting version 1
- ✅ User `lawyer_alice@firm.com` is recorded as the creator

---

## 2️⃣ Feature: Create a New Version

**What it does:** Saves changes to a document as a new version. Never overwrites the old content.

**API Endpoint:**
```
POST /api/documents/{document_id}/versions
```

**Request:**
```bash
curl -X POST "http://localhost:8000/api/documents/1/versions" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "This is a service agreement.\n\nTerms:\n1. Services will be provided\n2. Payment terms are Net 30\n3. Contract term is 1 year with auto-renewal\n4. Termination requires 30 days notice",
    "created_by": "lawyer_bob@firm.com",
    "change_summary": "Added contract term and termination clauses"
  }'
```

**Response (201 Created):**
```json
{
  "id": 2,
  "document_id": 1,
  "version_number": 2,
  "created_at": "2026-03-15T10:05:00",
  "created_by": "lawyer_bob@firm.com",
  "change_summary": "Added contract term and termination clauses",
  "is_significant": true
}
```

**Key Points:**
- ✅ New version created with version_number = 2
- ✅ Version 1 remains unchanged and accessible
- ✅ System detected significant changes (is_significant = true)
- ✅ Background notification will be sent (asynchronously)
- ✅ User `lawyer_bob@firm.com` is recorded

---

## 3️⃣ Feature: Compare Versions (Diff)

**What it does:** Shows exactly what changed between any two versions. Identifies added, removed, and modified lines.

**API Endpoint:**
```
GET /api/documents/{document_id}/diff?from_version={from}&to_version={to}
```

**Request:**
```bash
curl "http://localhost:8000/api/documents/1/diff?from_version=1&to_version=2"
```

**Response (200 OK):**
```json
{
  "document_id": 1,
  "from_version": 1,
  "to_version": 2,
  "from_created_at": "2026-03-15T10:00:00",
  "to_created_at": "2026-03-15T10:05:00",
  "from_created_by": "lawyer_alice@firm.com",
  "to_created_by": "lawyer_bob@firm.com",
  "differences": [
    {
      "type": "unchanged",
      "old_content": "This is a service agreement.",
      "new_content": "This is a service agreement.",
      "line_number": 1
    },
    {
      "type": "unchanged",
      "old_content": "",
      "new_content": "",
      "line_number": 2
    },
    {
      "type": "unchanged",
      "old_content": "Terms:",
      "new_content": "Terms:",
      "line_number": 3
    },
    {
      "type": "unchanged",
      "old_content": "1. Services will be provided",
      "new_content": "1. Services will be provided",
      "line_number": 4
    },
    {
      "type": "unchanged",
      "old_content": "2. Payment terms are Net 30",
      "new_content": "2. Payment terms are Net 30",
      "line_number": 5
    },
    {
      "type": "added",
      "old_content": null,
      "new_content": "3. Contract term is 1 year with auto-renewal",
      "line_number": 6
    },
    {
      "type": "added",
      "old_content": null,
      "new_content": "4. Termination requires 30 days notice",
      "line_number": 7
    }
  ],
  "summary": "2 line(s) added",
  "content_similarity_percentage": 83.33
}
```

**Understanding the Diff:**
- **"unchanged"**: These lines appear exactly the same in both versions
- **"added"**: These lines only exist in the new version (with `new_content`)
- **"removed"**: These lines only exist in the old version (with `old_content`)
- **"modified"**: Both `old_content` and `new_content` present (line was edited)

**Key Statistics:**
- `summary`: "2 line(s) added" - Quick overview of changes
- `content_similarity_percentage`: 83.33% - How much of the content is identical

**Key Points:**
- ✅ All lines are shown with clear categorization
- ✅ Can see context (unchanged lines too)
- ✅ Tracks who made each change
- ✅ Shows when each version was created
- ✅ Similarity percentage helps assess magnitude

---

## 4️⃣ Feature: Update Document Title

**What it does:** Changes the document title WITHOUT creating a new version. This is metadata-only.

**API Endpoint:**
```
PATCH /api/documents/{document_id}
```

**Request:**
```bash
curl -X PATCH "http://localhost:8000/api/documents/1" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Service Agreement - Client A v2"
  }'
```

**Response (200 OK):**
```json
{
  "id": 1,
  "title": "Service Agreement - Client A v2",
  "created_at": "2026-03-15T10:00:00",
  "updated_at": "2026-03-15T10:07:00",
  "created_by": "lawyer_alice@firm.com",
  "versions": [
    {
      "id": 1,
      "document_id": 1,
      "version_number": 1,
      ...
    },
    {
      "id": 2,
      "document_id": 1,
      "version_number": 2,
      ...
    }
  ]
}
```

**What Didn't Change:**
- ❌ No new version was created
- ❌ Versions remain the same (still v1 and v2)
- ❌ Content hasn't been modified
- ✅ Only the title in the document metadata changed
- ✅ `updated_at` timestamp reflects the metadata change

**Use Cases:**
- Fix typos in document title
- Update document naming scheme
- Add version info to title
- Organize documents

**Key Points:**
- ✅ Quick metadata updates without version overhead
- ✅ Useful for fixing naming mistakes
- ✅ Doesn't clutter version history

---

## 5️⃣ Feature: Delete Specific Version

**What it does:** Removes a specific version from the document. This DOES NOT delete the entire document.

**API Endpoint:**
```
DELETE /api/documents/{document_id}/versions/{version_number}
```

**Request:**
```bash
curl -X DELETE "http://localhost:8000/api/documents/1/versions/1"
```

**Success Response (204 No Content):**
- Version 1 is deleted
- Versions 2, 3, etc. remain untouched
- Document still exists

**Error Response (400 Bad Request):**
```json
{
  "detail": "Cannot delete version. Either version not found or it's the only version."
}
```

**Protection:**
- ❌ Cannot delete the last remaining version (safety guard)
- ✅ Must have at least 2 versions before deleting any

**Example: Before and After**
```
Before deletion:
- Document 1
  - Version 1 ← Want to delete
  - Version 2
  - Version 3

After deletion:
- Document 1
  - Version 2
  - Version 3

Result: Versions 2-3 remain intact, full history preserved
```

**Key Points:**
- ✅ Deletes specific version only
- ✅ Document not affected
- ✅ Other versions safe
- ✅ Cannot delete the only version (prevents accidental loss)
- ✅ Useful for removing erroneous/draft versions

---

## 6️⃣ Feature: Smart Notifications

**What it does:** Automatically detects significant changes and triggers notifications (in background).

**How It Works:**

1. **User uploads version 2**
2. System compares version 2 to version 1
3. If changes are significant → Notification queued (background)
4. User gets "Upload Successful" response immediately (doesn't wait)
5. Notification sends asynchronously

**What's Considered "Significant":**
- ✅ Multiple lines added/removed/changed
- ✅ Real content modification (>10% change)
- ✅ Structural changes to document

**What's NOT Significant:**
- ❌ Only whitespace changed
- ❌ Trailing spaces added
- ❌ Indentation modified
- ❌ Very minor edits (<10% change)

**Example: Insignificant Change**
```bash
curl -X POST "http://localhost:8000/api/documents/1/versions" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "This is a service agreement.\n\nTerms:\n1. Services will be provided\n2. Payment terms are Net 30\n3. Contract term is 1 year with auto-renewal\n4. Termination requires 30 days notice   ",
    "created_by": "lawyer_alice@firm.com",
    "change_summary": "Fixed formatting"
  }'
```

**Response:**
```json
{
  "version_number": 3,
  "is_significant": false  ← Only trailing spaces added
}
```

**Key Points:**
- ✅ Prevents notification spam for trivial changes
- ✅ Respects lawyer workflow
- ✅ Background async processing
- ✅ Check `is_significant` flag in response to see if notification was sent

---

## 7️⃣ Additional Operations

### List All Documents
```bash
curl "http://localhost:8000/api/documents"
```

**Response:**
```json
[
  {
    "id": 1,
    "title": "Service Agreement - Client A v2",
    "created_at": "2026-03-15T10:00:00",
    "updated_at": "2026-03-15T10:07:00",
    "created_by": "lawyer_alice@firm.com",
    "versions": [...]
  },
  ...
]
```

### Get Specific Document
```bash
curl "http://localhost:8000/api/documents/1"
```

### List All Versions of a Document
```bash
curl "http://localhost:8000/api/documents/1/versions"
```

**Response:**
```json
[
  {
    "id": 1,
    "document_id": 1,
    "version_number": 1,
    ...
  },
  {
    "id": 2,
    "document_id": 1,
    "version_number": 2,
    ...
  },
  ...
]
```

### Get Specific Version Content
```bash
curl "http://localhost:8000/api/documents/1/versions/1"
```

### Delete Entire Document
```bash
curl -X DELETE "http://localhost:8000/api/documents/1"
```

**Warning:** This deletes the document AND all its versions permanently.

---

## 🧪 Testing Scenarios

### Scenario 1: Complete Workflow
```bash
# 1. Create contract
curl -X POST "http://localhost:8000/api/documents" \
  -d '{"title": "NDA", "content": "This is an NDA", "created_by": "user1"}'
# Note document_id=1

# 2. Add requirements (significant change)
curl -X POST "http://localhost:8000/api/documents/1/versions" \
  -d '{"content": "This is an NDA\n\nRequirements: ...", "created_by": "user2"}'

# 3. Compare changes
curl "http://localhost:8000/api/documents/1/diff?from_version=1&to_version=2"

# 4. Fix title
curl -X PATCH "http://localhost:8000/api/documents/1" \
  -d '{"title": "NDA - Final"}'

# 5. View all versions
curl "http://localhost:8000/api/documents/1/versions"
```

### Scenario 2: Testing Significance Detection
```bash
# Create document
DOC_ID=$(curl -s -X POST "http://localhost:8000/api/documents" \
  -d '{"title": "Test", "content": "Original", "created_by": "user1"}' | jq '.id')

# Add significant change → is_significant=true
curl -s -X POST "http://localhost:8000/api/documents/$DOC_ID/versions" \
  -d '{"content": "Original\n\nNew paragraph", "created_by": "user2"}' | jq '.is_significant'

# Add minor change (whitespace) → is_significant=false
curl -s -X POST "http://localhost:8000/api/documents/$DOC_ID/versions" \
  -d '{"content": "Original\n\nNew paragraph   ", "created_by": "user2"}' | jq '.is_significant'
```

### Scenario 3: Testing Safety (Deletion Protection)
```bash
# Create document with only 1 version
DOC_ID=$(curl -s -X POST "http://localhost:8000/api/documents" \
  -d '{"title": "Test", "content": "Test", "created_by": "user"}' | jq '.id')

# Try to delete the only version
curl -X DELETE "http://localhost:8000/api/documents/$DOC_ID/versions/1"
# Response: 400 Bad Request (protected!)

# Create another version
curl -X POST "http://localhost:8000/api/documents/$DOC_ID/versions" \
  -d '{"content": "Updated", "created_by": "user"}'

# Now we can delete version 1
curl -X DELETE "http://localhost:8000/api/documents/$DOC_ID/versions/1"
# Response: 204 No Content (success!)
```

---

## 🔍 Audit Trail & Logging

Every action is logged. Check the server console for:

```
[AUDIT] CREATE | Doc: 1 | User: lawyer_alice@firm.com | Details: Document created: Service Agreement v1
[AUDIT] UPDATE_TITLE | Doc: 1 | User: lawyer_alice@firm.com | Details: Title updated to: Service Agreement v2
NOTIFICATION: 📝 Legal Document Updated
Document: Service Agreement v2 (ID: 1)
Version: 1 → 2
Modified by: lawyer_bob@firm.com
Summary: 2 line(s) added
```

---

## 📱 API Response Status Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | OK - Operation succeeded | GET /api/documents/1 |
| 201 | Created - Resource created | POST /api/documents |
| 204 | No Content - Deletion successful | DELETE /api/documents/1 |
| 400 | Bad Request - Invalid data | DELETE last version |
| 404 | Not Found - Resource doesn't exist | GET /api/documents/999 |
| 500 | Server Error - Something went wrong | Database connection error |

---

## 🚨 Common Issues & Solutions

### Issue: "Version not found"
**Cause:** Trying to access non-existent version
**Solution:** List versions first with `GET /api/documents/{id}/versions`

### Issue: "Cannot delete version. It's the only version."
**Cause:** Trying to delete the last remaining version
**Solution:** Create another version first, then delete the old one

### Issue: Server won't start
**Cause:** Port 8000 already in use
**Solution:** `lsof -i :8000` to find process, then `kill -9 <PID>`

### Issue: Notification not sent
**Cause:** Change was not significant (is_significant=false)
**Solution:** Make bigger changes (more than just whitespace)

---

## ✅ Verification Checklist

- [ ] Server running at `http://localhost:8000`
- [ ] Can access Swagger UI at `http://localhost:8000/docs`
- [ ] Can create document (POST /api/documents)
- [ ] Can create version (POST /api/documents/{id}/versions)
- [ ] Can compare versions (GET /api/documents/{id}/diff)
- [ ] Can update title (PATCH /api/documents/{id})
- [ ] Can list versions (GET /api/documents/{id}/versions)
- [ ] Deletion protection works (try to delete only version)
- [ ] Tests pass (`bash test_api.sh`)

---

**For more technical details, see COMPARISON_LOGIC.md**
