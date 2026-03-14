"""
Diff Engine for comparing document versions.

This module provides intelligent comparison between two document versions,
identifying added, removed, and modified lines. It generates both
structured diff data and human-readable summaries.
"""

import difflib
from typing import List, Tuple
from dataclasses import dataclass
from datetime import datetime


@dataclass
class DiffLineItem:
    """Represents a single line in a diff"""
    type: str  # 'added', 'removed', 'unchanged', 'modified'
    old_content: str = None
    new_content: str = None
    line_number: int = None


class DiffEngine:
    """
    Intelligent diff engine for comparing document versions.
    
    Uses Python's difflib.SequenceMatcher for accurate line-by-line comparison.
    Generates both structured diff data and human-readable summaries.
    """

    @staticmethod
    def compare_versions(old_content: str, new_content: str) -> Tuple[List[DiffLineItem], dict]:
        """
        Compare two versions of content and return detailed differences.
        
        Args:
            old_content: Original document content
            new_content: New document content
            
        Returns:
            Tuple of (diff_lines, summary_stats)
            - diff_lines: List of DiffLineItem objects
            - summary_stats: Dict with statistics about the changes
        """
        old_lines = old_content.splitlines(keepends=False)
        new_lines = new_content.splitlines(keepends=False)

        # Use SequenceMatcher for accurate comparison
        matcher = difflib.SequenceMatcher(None, old_lines, new_lines)
        opcodes = matcher.get_opcodes()

        diff_lines = []
        stats = {
            "added_lines": 0,
            "removed_lines": 0,
            "modified_lines": 0,
            "unchanged_lines": 0,
        }

        old_line_num = 0
        new_line_num = 0

        for tag, i1, i2, j1, j2 in opcodes:
            if tag == "equal":
                # Lines that haven't changed
                for i in range(i1, i2):
                    diff_lines.append(
                        DiffLineItem(
                            type="unchanged",
                            old_content=old_lines[i],
                            new_content=old_lines[i],
                            line_number=i + 1,
                        )
                    )
                stats["unchanged_lines"] += (i2 - i1)
                old_line_num = i2
                new_line_num = j2

            elif tag == "delete":
                # Lines removed
                for i in range(i1, i2):
                    diff_lines.append(
                        DiffLineItem(
                            type="removed",
                            old_content=old_lines[i],
                            new_content=None,
                            line_number=i + 1,
                        )
                    )
                stats["removed_lines"] += (i2 - i1)
                old_line_num = i2

            elif tag == "insert":
                # Lines added
                for j in range(j1, j2):
                    diff_lines.append(
                        DiffLineItem(
                            type="added",
                            old_content=None,
                            new_content=new_lines[j],
                            line_number=j + 1,
                        )
                    )
                stats["added_lines"] += (j2 - j1)
                new_line_num = j2

            elif tag == "replace":
                # Lines that were modified
                # Match old and new lines for better display
                old_segment = old_lines[i1:i2]
                new_segment = new_lines[j1:j2]

                for old_line, new_line in zip(old_segment, new_segment):
                    diff_lines.append(
                        DiffLineItem(
                            type="modified",
                            old_content=old_line,
                            new_content=new_line,
                            line_number=i1 + 1,
                        )
                    )
                    stats["modified_lines"] += 1

                # If segments are different lengths, handle the extra lines
                if len(old_segment) > len(new_segment):
                    for old_line in old_segment[len(new_segment) :]:
                        diff_lines.append(
                            DiffLineItem(
                                type="removed",
                                old_content=old_line,
                                new_content=None,
                                line_number=i1 + 1,
                            )
                        )
                        stats["removed_lines"] += 1

                elif len(new_segment) > len(old_segment):
                    for new_line in new_segment[len(old_segment) :]:
                        diff_lines.append(
                            DiffLineItem(
                                type="added",
                                old_content=None,
                                new_content=new_line,
                                line_number=j1 + 1,
                            )
                        )
                        stats["added_lines"] += 1

        return diff_lines, stats

    @staticmethod
    def generate_summary(stats: dict, old_content: str, new_content: str) -> str:
        """
        Generate a human-readable summary of changes.
        
        Args:
            stats: Statistics dict from compare_versions
            old_content: Original content
            new_content: New content
            
        Returns:
            Human-readable summary string
        """
        added = stats["added_lines"]
        removed = stats["removed_lines"]
        modified = stats["modified_lines"]

        summary_parts = []

        if added > 0:
            summary_parts.append(f"{added} line(s) added")
        if removed > 0:
            summary_parts.append(f"{removed} line(s) removed")
        if modified > 0:
            summary_parts.append(f"{modified} line(s) modified")

        if not summary_parts:
            # Check if only whitespace changed
            if old_content.strip() == new_content.strip():
                return "Only whitespace/formatting changed"
            else:
                return "No changes detected"

        return "; ".join(summary_parts)

    @staticmethod
    def calculate_similarity(old_content: str, new_content: str) -> float:
        """
        Calculate how similar two versions are.
        
        Args:
            old_content: Original content
            new_content: New content
            
        Returns:
            Similarity ratio from 0-100 (higher = more similar)
        """
        # Normalize by removing extra whitespace for comparison
        old_lines = old_content.splitlines()
        new_lines = new_content.splitlines()

        matcher = difflib.SequenceMatcher(None, old_lines, new_lines)
        ratio = matcher.ratio()  # Returns 0-1

        return round(ratio * 100, 2)

    @staticmethod
    def has_significant_changes(old_content: str, new_content: str, threshold: float = 0.05) -> bool:
        """
        Determine if changes between two versions are significant.
        
        Changes are considered insignificant if:
        - Only whitespace changed
        - Very minor edits (< threshold percentage of content changed)
        
        Args:
            old_content: Original content
            new_content: New content
            threshold: Minimum percentage of changes to be considered significant (0-1)
            
        Returns:
            True if changes are significant, False otherwise
        """
        # If exactly the same
        if old_content == new_content:
            return False

        # If only whitespace differs
        if old_content.strip() == new_content.strip():
            return False

        # Calculate what percentage of lines changed
        old_lines = old_content.splitlines()
        new_lines = new_content.splitlines()

        matcher = difflib.SequenceMatcher(None, old_lines, new_lines)
        ratio = matcher.ratio()

        # If similarity is above (1 - threshold), changes are minor
        if ratio > (1 - threshold):
            return False

        return True
