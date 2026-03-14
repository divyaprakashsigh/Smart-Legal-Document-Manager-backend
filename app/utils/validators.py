"""
Validators for determining significance of changes and other business logic.
"""

from difflib import SequenceMatcher


class SignificanceValidator:
    """
    Determines whether changes between document versions are significant enough
    to trigger notifications.
    """

    # Configuration for significance detection
    WHITESPACE_ONLY_THRESHOLD = 0.95  # 95% similarity = likely just whitespace
    MINOR_EDIT_THRESHOLD = 0.90  # 90% similarity = minor edits only

    @staticmethod
    def is_significant_change(old_content: str, new_content: str) -> bool:
        """
        Determine if the change between two versions is significant.

        A change is considered INSIGNIFICANT if:
        1. Content is identical
        2. Only whitespace changed
        3. Very minor edits (high similarity)

        Args:
            old_content: Original document content
            new_content: New document content

        Returns:
            True if significant, False if insignificant
        """
        # Case 1: Identical content
        if old_content == new_content:
            return False

        # Case 2: Whitespace only changes
        if old_content.strip() == new_content.strip():
            return False

        # Case 3: Calculate similarity
        old_lines = old_content.splitlines()
        new_lines = new_content.splitlines()

        matcher = SequenceMatcher(None, old_lines, new_lines)
        similarity = matcher.ratio()

        # If similarity is very high, it's just minor edits
        if similarity > SignificanceValidator.MINOR_EDIT_THRESHOLD:
            return False

        return True

    @staticmethod
    def get_change_magnitude(old_content: str, new_content: str) -> str:
        """
        Get a human-readable description of change magnitude.

        Returns:
            One of: "none", "minor", "moderate", "major"
        """
        if old_content == new_content:
            return "none"

        old_lines = old_content.splitlines()
        new_lines = new_content.splitlines()

        if len(old_lines) == 0 and len(new_lines) == 0:
            return "none"

        matcher = SequenceMatcher(None, old_lines, new_lines)
        similarity = matcher.ratio()

        if similarity > 0.95:
            return "minor"
        elif similarity > 0.80:
            return "moderate"
        else:
            return "major"
