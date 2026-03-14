# Smart Legal Document Manager

A production-ready system for lawyers to track changes in legal documents with comprehensive version control, intelligent diff comparison, and async notifications.

## 🎯 Features

### 1. **Document Version Control**
- Create new documents with initial content
- Every edit creates a new immutable version
- Original content is never overwritten
- Automatic tracking of who changed what and when

### 2. **Smart Diff Comparison**
- Compare any two versions of a document
- Clearly identify added, removed, and modified lines
- Content similarity percentage
- Human-readable change summaries

### 3. **Intelligent Notifications**
- Background notifications for significant changes only
- Ignores whitespace-only and minor edits
- Async processing doesn't block API responses
- Audit trail logging for all operations

### 4. **Document Management**
- Update document titles independently (no new version)
- Safe deletion of specific versions (prevents accidental loss of history)
- Document-level deletion with all versions
- Complete audit trail

## 🏗️ Architecture

```
/Users/abhayyadav/Desktop/mikele/
├── app/
│   ├── models/              # SQLAlchemy ORM models
│   │   ├── document.py      # Document entity
│   │   └── version.py       # DocumentVersion entity
│   ├── schemas/             # Pydantic request/response schemas
│   │   ├── document.py
│   │   └── version.py
│   ├── services/            # Business logic layer
│   │   ├── document_service.py
│   │   ├── diff_service.py
│   │   └── notification_service.py
│   ├── routes/              # API endpoints
│   │   └── __init__.py
│   ├── utils/               # Utility functions
│   │   ├── diff_engine.py   # Intelligent diff algorithm
│   │   └── validators.py    # Change significance detection
│   ├── tasks/               # Background tasks
│   │   └── __init__.py
│   ├── db.py                # Database configuration
│   └── main.py              # FastAPI app factory
├── tests/                   # Test files
├── main.py                  # Entry point
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- pip or poetry

### Installation

1. **Clone and install dependencies:**
```bash
cd /Users/abhayyadav/Desktop/mikele
pip install -r requirements.txt
```

2. **Run the application:**
```bash
python main.py
```

The API will be available at `http://localhost:8000`

### Access the API Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 📖 User Guide - Testing Features

### Feature 1: Create a Document

**Create a new legal document:**

```bash
curl -X POST "http://localhost:8000/api/documents" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Service Agreement v1",
    "content": "This is a service agreement.\n\nTerms:\n1. Services will be provided\n2. Payment terms are Net 30",
    "created_by": "lawyer_alice@firm.com"
  }'
```

**Expected Response:**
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

---

### Feature 2: Create New Versions

**Add a significant change:**

```bash
curl -X POST "http://localhost:8000/api/documents/1/versions" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "This is a service agreement.\n\nTerms:\n1. Services will be provided\n2. Payment terms are Net 30\n3. Contract term is 1 year with auto-renewal\n4. Termination requires 30 days notice",
    "created_by": "lawyer_bob@firm.com",
    "change_summary": "Added contract term and termination clauses"
  }'
```

**Add a minor change (only whitespace):**

```bash
curl -X POST "http://localhost:8000/api/documents/1/versions" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "This is a service agreement.\n\nTerms:\n1.  Services will be provided\n2. Payment terms are Net 30\n3. Contract term is 1 year with auto-renewal\n4. Termination requires 30 days notice",
    "created_by": "lawyer_bob@firm.com",
    "change_summary": "Fixed formatting"
  }'
```

**Response shows `is_significant: false` for minor changes - notifications won't be triggered.**

---

### Feature 3: Compare Versions (Diff Feature)

**Get diff between version 1 and 2:**

```bash
curl -X GET "http://localhost:8000/api/documents/1/diff?from_version=1&to_version=2"
```

**Expected Response:**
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
  "content_similarity_percentage": 85.71
}
```

**The response clearly shows:**
- ✅ Lines that are unchanged
- ✅ Lines that were added (with new_content only)
- ✅ Lines that were removed (with old_content only)
- ✅ Lines that were modified (with both old_content and new_content)
- ✅ Similarity percentage
- ✅ Human-readable summary

---

### Feature 4: Update Document Title

**Update only the title (no new version):**

```bash
curl -X PATCH "http://localhost:8000/api/documents/1" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Service Agreement - Client A v2"
  }'
```

**Response:**
```json
{
  "id": 1,
  "title": "Service Agreement - Client A v2",
  "created_at": "2026-03-15T10:00:00",
  "updated_at": "2026-03-15T10:07:00",
  "created_by": "lawyer_alice@firm.com",
  "versions": [...]  // Versions unchanged
}
```

**Key Point:** The `updated_at` timestamp changes, but NO new version is created.

---

### Feature 5: View Document History

**List all versions of a document:**

```bash
curl -X GET "http://localhost:8000/api/documents/1/versions"
```

---

### Feature 6: Delete Specific Version

**Delete version 2 (but keep others):**

```bash
curl -X DELETE "http://localhost:8000/api/documents/1/versions/2"
```

**Expected:** Status 204 No Content

**Try to delete when it's the only version:**

```bash
curl -X DELETE "http://localhost:8000/api/documents/1/versions/1"
```

**Expected:** Status 400 with message about being unable to delete the only version.

---

### Feature 7: Delete Entire Document

**Permanently delete document and all versions:**

```bash
curl -X DELETE "http://localhost:8000/api/documents/1"
```

---

### Feature 8: Verify Data Safety

**Test crash recovery:**

1. Create a document
2. Start creating a new version but interrupt the request
3. Check that partial data isn't saved:

```bash
curl -X GET "http://localhost:8000/api/documents/1/versions"
```

**Result:** Only complete versions exist. Partial/incomplete versions aren't saved.

---

## 🔍 How the Comparison Logic Works

### The Diff Engine (`app/utils/diff_engine.py`)

The comparison algorithm uses Python's `difflib.SequenceMatcher` for accurate line-by-line comparison:

1. **Split Content into Lines:** Both old and new documents are split into lines

2. **Generate Opcodes:** `SequenceMatcher.get_opcodes()` produces instructions:
   - `equal`: Lines unchanged
   - `delete`: Lines removed from old
   - `insert`: Lines added in new
   - `replace`: Lines modified

3. **Classify Changes:**
   - **Added:** Lines only in new document
   - **Removed:** Lines only in old document
   - **Modified:** Lines with content differences (intelligently matched)
   - **Unchanged:** Lines that remain the same

4. **Calculate Similarity:** Using `SequenceMatcher.ratio()` to compute how much of the content is identical (0-1 scale, shown as 0-100 percentage)

5. **Generate Summary:** Count each type and create readable summary like "2 line(s) added; 1 line(s) removed"

### Significance Detection (`app/utils/validators.py`)

Determines if a change should trigger notifications:

**A change is NOT significant if:**
- Content is identical
- Only whitespace differs (`old_content.strip() == new_content.strip()`)
- Changes are minor (>90% content similarity)

**Example:**
- Adding a space → NOT significant
- Changing indentation → NOT significant
- Adding 10 lines to 100-line document → NOT significant
- Rewriting a paragraph → IS significant

### Why This Matters

✅ **For Product Integrity:**
- Lawyers only get notified about real changes
- No notification spam for typo fixes

✅ **For Data Safety:**
- All versions stored immutably
- Original content never overwritten
- Transaction-based saves ensure consistency

✅ **For Lawyer Efficiency:**
- Easy to see what actually changed
- Can compare any two points in time
- Audit trail for compliance

## 🛡️ Data Safety Features

### Transaction Safety
- All database writes use transactions
- Partial saves are rolled back automatically
- Crash during upload doesn't corrupt data

### Immutable History
- Once saved, version content cannot be changed
- Only new versions can be created
- Full audit trail preserved

### Atomic Operations
- Document title updates are atomic
- Version creation includes metadata in one transaction
- No partial data states

### Version Integrity
- Cannot delete the last version of a document
- Deleting a version doesn't affect others
- Deleting a document explicitly requires document-level delete

## 🔐 API Endpoints Summary

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/documents` | Create new document |
| GET | `/api/documents` | List all documents |
| GET | `/api/documents/{id}` | Get document details |
| PATCH | `/api/documents/{id}` | Update document title |
| DELETE | `/api/documents/{id}` | Delete entire document |
| POST | `/api/documents/{id}/versions` | Create new version |
| GET | `/api/documents/{id}/versions` | List versions |
| GET | `/api/documents/{id}/versions/{num}` | Get specific version |
| DELETE | `/api/documents/{id}/versions/{num}` | Delete version |
| GET | `/api/documents/{id}/diff` | Compare two versions |

## 📊 Database Schema

### documents table
```sql
CREATE TABLE documents (
    id INTEGER PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(100) NOT NULL
);
```

### document_versions table
```sql
CREATE TABLE document_versions (
    id INTEGER PRIMARY KEY,
    document_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    version_number INTEGER NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(100) NOT NULL,
    change_summary VARCHAR(500),
    is_significant BOOLEAN DEFAULT 1,
    FOREIGN KEY(document_id) REFERENCES documents(id) ON DELETE CASCADE
);
```

## 🧪 Testing Scenarios

### Test Case 1: Create → Update → Compare
```bash
# 1. Create document
curl -X POST "http://localhost:8000/api/documents" \
  -H "Content-Type: application/json" \
  -d '{"title": "Contract", "content": "Original content", "created_by": "user1"}'
# Note document_id (e.g., 1)

# 2. Create version with changes
curl -X POST "http://localhost:8000/api/documents/1/versions" \
  -H "Content-Type: application/json" \
  -d '{"content": "Updated content with more details", "created_by": "user2"}'

# 3. Compare
curl "http://localhost:8000/api/documents/1/diff?from_version=1&to_version=2"
```

### Test Case 2: Insignificant Change
```bash
curl -X POST "http://localhost:8000/api/documents/1/versions" \
  -H "Content-Type: application/json" \
  -d '{"content": "Updated content with more details ", "created_by": "user2"}'
# Note: Added trailing space - should be is_significant=false
```

### Test Case 3: Version Deletion Protection
```bash
# Try to delete when only 1 version exists
curl -X DELETE "http://localhost:8000/api/documents/2/versions/1"
# Should return 400 error
```

## 📝 Logging & Audit Trail

All operations are logged to the console:

```
[AUDIT] CREATE | Doc: 1 | User: lawyer_alice@firm.com | Time: 2026-03-15T10:00:00 | Details: Document created: Service Agreement
[AUDIT] UPDATE_TITLE | Doc: 1 | User: User | Time: 2026-03-15T10:07:00 | Details: Title updated to: Service Agreement v2
NOTIFICATION: 📝 Legal Document Updated
Document: Service Agreement v2 (ID: 1)
Version: 1 → 2
Modified by: lawyer_bob@firm.com
Time: 2026-03-15T10:05:00
Summary: 2 line(s) added
```

## 🚀 Production Deployment

### For PostgreSQL:
```bash
export DATABASE_URL="postgresql://user:password@localhost/legal_docs"
python main.py
```

### For Production Server (with Gunicorn):
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 main:app
```

### With Notifications Integration:
Modify `app/services/notification_service.py` to integrate:
- Email (SendGrid, AWS SES)
- Slack webhooks
- PagerDuty alerts
- Database audit tables

## 📦 Dependencies

- **fastapi** (0.109.0): Modern Python web framework
- **uvicorn** (0.27.0): ASGI server
- **sqlalchemy** (2.0.25): ORM for database
- **pydantic** (2.5.3): Data validation
- **python-dotenv** (1.0.0): Environment variables

## 🤝 Project Structure Philosophy

This project is designed for **production readiness** and **team onboarding**:

- **Separation of Concerns**: Models, schemas, services, routes are separate
- **Service Layer**: All business logic is in services, not routes
- **Clear Naming**: File and function names clearly indicate purpose
- **Documentation**: Docstrings and comments explain the "why"
- **Error Handling**: Proper HTTP status codes and error messages
- **Async-Ready**: Background tasks don't block API responses
- **Testability**: Services are easy to unit test in isolation

## ❓ FAQ

**Q: What happens if the system crashes during version upload?**
A: SQLAlchemy transactions ensure atomicity. Either the entire version is saved or nothing is, preventing partial/corrupted data.

**Q: How do I know what changed between versions?**
A: Use the `/diff` endpoint. It shows every line that was added, removed, or modified with clear before/after comparison.

**Q: Can I recover a deleted version?**
A: No, deleted versions are gone. However, you cannot delete the last version of a document as a safety measure.

**Q: Will I get notified about every small change?**
A: No, only significant changes trigger notifications. Whitespace changes and minor edits are ignored.

**Q: Can I update the title without creating a new version?**
A: Yes, use the PATCH endpoint to update the title only. This doesn't create a new version.

## 📞 Support

For issues or questions about the implementation, refer to:
1. Code comments in the relevant module
2. Pydantic schemas for request/response validation
3. Database models in `app/models/`
4. Service layer in `app/services/`

---

**Built with attention to product quality and engineer mindfulness** 🎯
# Smart-Legal-Document-Manager-backend
