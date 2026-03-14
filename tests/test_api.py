"""
Comprehensive test suite for Smart Legal Document Manager.

Run tests with: pytest tests/ -v
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db import get_db, Base
from app.models.document import Document
from app.models.version import DocumentVersion
from app.utils.diff_engine import DiffEngine
from app.utils.validators import SignificanceValidator

# Use in-memory SQLite for tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


class TestDocumentCreation:
    """Test document creation"""

    def test_create_document(self):
        """Test creating a new document"""
        response = client.post(
            "/api/documents",
            json={
                "title": "Test Contract",
                "content": "This is a test contract.",
                "created_by": "test_user",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Contract"
        assert data["created_by"] == "test_user"
        assert len(data["versions"]) == 1
        assert data["versions"][0]["version_number"] == 1

    def test_get_document(self):
        """Test retrieving a document"""
        # Create first
        create_response = client.post(
            "/api/documents",
            json={
                "title": "Test Contract",
                "content": "Content",
                "created_by": "user1",
            },
        )
        doc_id = create_response.json()["id"]

        # Get
        response = client.get(f"/api/documents/{doc_id}")
        assert response.status_code == 200
        assert response.json()["id"] == doc_id

    def test_list_documents(self):
        """Test listing all documents"""
        response = client.get("/api/documents")
        assert response.status_code == 200
        assert isinstance(response.json(), list)


class TestVersioning:
    """Test document versioning"""

    def test_create_version(self):
        """Test creating a new version"""
        # Create document
        doc_response = client.post(
            "/api/documents",
            json={
                "title": "Test",
                "content": "Original content",
                "created_by": "user1",
            },
        )
        doc_id = doc_response.json()["id"]

        # Create version
        response = client.post(
            f"/api/documents/{doc_id}/versions",
            json={
                "content": "Updated content with changes",
                "created_by": "user2",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["version_number"] == 2
        assert data["created_by"] == "user2"

    def test_list_versions(self):
        """Test listing all versions"""
        doc_response = client.post(
            "/api/documents",
            json={
                "title": "Test",
                "content": "Content",
                "created_by": "user1",
            },
        )
        doc_id = doc_response.json()["id"]

        response = client.get(f"/api/documents/{doc_id}/versions")
        assert response.status_code == 200
        versions = response.json()
        assert len(versions) >= 1


class TestDiffComparison:
    """Test diff comparison feature"""

    def test_compare_versions(self):
        """Test comparing two versions"""
        # Create document
        doc_response = client.post(
            "/api/documents",
            json={
                "title": "Contract",
                "content": "Line 1\nLine 2\nLine 3",
                "created_by": "user1",
            },
        )
        doc_id = doc_response.json()["id"]

        # Create version with changes
        client.post(
            f"/api/documents/{doc_id}/versions",
            json={
                "content": "Line 1\nLine 2 Modified\nLine 3\nLine 4 New",
                "created_by": "user2",
            },
        )

        # Compare
        response = client.get(
            f"/api/documents/{doc_id}/diff",
            params={"from_version": 1, "to_version": 2},
        )
        assert response.status_code == 200
        data = response.json()
        assert "differences" in data
        assert "summary" in data
        assert data["content_similarity_percentage"] < 100


class TestSignificanceDetection:
    """Test significance detection for changes"""

    def test_insignificant_whitespace_change(self):
        """Test that whitespace-only changes are marked insignificant"""
        # Create document
        doc_response = client.post(
            "/api/documents",
            json={
                "title": "Test",
                "content": "Original text",
                "created_by": "user1",
            },
        )
        doc_id = doc_response.json()["id"]

        # Create version with just whitespace change
        response = client.post(
            f"/api/documents/{doc_id}/versions",
            json={
                "content": "Original text   ",  # Just added spaces
                "created_by": "user2",
            },
        )
        assert response.status_code == 201
        assert response.json()["is_significant"] == False

    def test_significant_content_change(self):
        """Test that real changes are marked significant"""
        doc_response = client.post(
            "/api/documents",
            json={
                "title": "Test",
                "content": "Original text",
                "created_by": "user1",
            },
        )
        doc_id = doc_response.json()["id"]

        response = client.post(
            f"/api/documents/{doc_id}/versions",
            json={
                "content": "Completely different text",
                "created_by": "user2",
            },
        )
        assert response.status_code == 201
        assert response.json()["is_significant"] == True


class TestDocumentUpdate:
    """Test document metadata updates"""

    def test_update_title(self):
        """Test updating document title"""
        doc_response = client.post(
            "/api/documents",
            json={
                "title": "Original Title",
                "content": "Content",
                "created_by": "user1",
            },
        )
        doc_id = doc_response.json()["id"]

        # Update title
        response = client.patch(
            f"/api/documents/{doc_id}",
            json={"title": "Updated Title"},
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Updated Title"

        # Verify version count didn't change (no new version)
        versions = client.get(f"/api/documents/{doc_id}/versions").json()
        assert len(versions) == 1


class TestDeletion:
    """Test deletion operations"""

    def test_delete_version(self):
        """Test deleting a specific version"""
        doc_response = client.post(
            "/api/documents",
            json={"title": "Test", "content": "v1", "created_by": "user1"},
        )
        doc_id = doc_response.json()["id"]

        # Create second version
        client.post(
            f"/api/documents/{doc_id}/versions",
            json={"content": "v2", "created_by": "user2"},
        )

        # Delete first version
        response = client.delete(f"/api/documents/{doc_id}/versions/1")
        assert response.status_code == 204

    def test_cannot_delete_only_version(self):
        """Test that we can't delete the only version"""
        doc_response = client.post(
            "/api/documents",
            json={"title": "Test", "content": "Content", "created_by": "user1"},
        )
        doc_id = doc_response.json()["id"]

        response = client.delete(f"/api/documents/{doc_id}/versions/1")
        assert response.status_code == 400

    def test_delete_document(self):
        """Test deleting entire document"""
        doc_response = client.post(
            "/api/documents",
            json={"title": "Test", "content": "Content", "created_by": "user1"},
        )
        doc_id = doc_response.json()["id"]

        response = client.delete(f"/api/documents/{doc_id}")
        assert response.status_code == 204

        # Verify it's gone
        get_response = client.get(f"/api/documents/{doc_id}")
        assert get_response.status_code == 404


class TestDiffEngine:
    """Unit tests for diff engine"""

    def test_diff_added_lines(self):
        """Test detecting added lines"""
        old = "Line 1\nLine 2"
        new = "Line 1\nLine 2\nLine 3"

        diff_lines, stats = DiffEngine.compare_versions(old, new)
        assert stats["added_lines"] == 1
        assert stats["removed_lines"] == 0

    def test_diff_removed_lines(self):
        """Test detecting removed lines"""
        old = "Line 1\nLine 2\nLine 3"
        new = "Line 1\nLine 2"

        diff_lines, stats = DiffEngine.compare_versions(old, new)
        assert stats["removed_lines"] == 1
        assert stats["added_lines"] == 0

    def test_similarity_calculation(self):
        """Test similarity calculation"""
        old = "This is test content"
        new = "This is test content"

        similarity = DiffEngine.calculate_similarity(old, new)
        assert similarity == 100.0

    def test_identical_content(self):
        """Test that identical content returns 0 changes"""
        content = "Test content\nLine 2"
        diff_lines, stats = DiffEngine.compare_versions(content, content)

        assert stats["added_lines"] == 0
        assert stats["removed_lines"] == 0
        assert stats["modified_lines"] == 0


class TestSignificanceValidator:
    """Unit tests for significance validator"""

    def test_identical_not_significant(self):
        """Test that identical content is not significant"""
        content = "Test content"
        assert SignificanceValidator.is_significant_change(content, content) == False

    def test_whitespace_not_significant(self):
        """Test that whitespace changes are not significant"""
        old = "Test content"
        new = "Test content   "
        assert SignificanceValidator.is_significant_change(old, new) == False

    def test_real_change_is_significant(self):
        """Test that real changes are significant"""
        old = "Original content"
        new = "Completely different content"
        assert SignificanceValidator.is_significant_change(old, new) == True

    def test_magnitude_detection(self):
        """Test change magnitude detection"""
        old = "Content"
        new = "Content "  # Whitespace only
        magnitude = SignificanceValidator.get_change_magnitude(old, new)
        assert magnitude == "none"

        new2 = "Content with a small addition"
        magnitude2 = SignificanceValidator.get_change_magnitude(old, new2)
        assert magnitude2 in ["minor", "moderate", "major"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
