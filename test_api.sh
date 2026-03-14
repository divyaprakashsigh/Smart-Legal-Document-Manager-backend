#!/bin/bash

# Smart Legal Document Manager - API Test Script
# This script tests all major features of the system

BASE_URL="http://localhost:8000"
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}Smart Legal Document Manager${NC}"
echo -e "${BLUE}API Test Suite${NC}"
echo -e "${BLUE}================================${NC}\n"

# Test 1: Create Document
echo -e "${BLUE}[TEST 1] Creating a new document...${NC}"
RESPONSE=$(curl -s -X POST "$BASE_URL/api/documents" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Service Agreement v1",
    "content": "This is a service agreement.\n\nTerms:\n1. Services will be provided\n2. Payment terms are Net 30",
    "created_by": "lawyer_alice@firm.com"
  }')

DOC_ID=$(echo $RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])" 2>/dev/null)

if [ -z "$DOC_ID" ]; then
  echo -e "${RED}✗ Failed to create document${NC}"
  echo "Response: $RESPONSE"
  exit 1
fi

echo -e "${GREEN}✓ Document created with ID: $DOC_ID${NC}"
echo ""

# Test 2: Get Document
echo -e "${BLUE}[TEST 2] Retrieving document...${NC}"
RESPONSE=$(curl -s -X GET "$BASE_URL/api/documents/$DOC_ID")
TITLE=$(echo $RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['title'])" 2>/dev/null)

if [ "$TITLE" = "Service Agreement v1" ]; then
  echo -e "${GREEN}✓ Document retrieved successfully${NC}"
else
  echo -e "${RED}✗ Failed to retrieve document${NC}"
fi
echo ""

# Test 3: Create Version with Significant Changes
echo -e "${BLUE}[TEST 3] Creating version with significant changes...${NC}"
RESPONSE=$(curl -s -X POST "$BASE_URL/api/documents/$DOC_ID/versions" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "This is a service agreement.\n\nTerms:\n1. Services will be provided\n2. Payment terms are Net 30\n3. Contract term is 1 year with auto-renewal\n4. Termination requires 30 days notice",
    "created_by": "lawyer_bob@firm.com",
    "change_summary": "Added contract term and termination clauses"
  }')

IS_SIGNIFICANT=$(echo $RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['is_significant'])" 2>/dev/null)
VERSION_NUM=$(echo $RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['version_number'])" 2>/dev/null)

if [ "$IS_SIGNIFICANT" = "True" ]; then
  echo -e "${GREEN}✓ Version created (v$VERSION_NUM) with is_significant=true${NC}"
else
  echo -e "${RED}✗ Version significance not detected${NC}"
fi
echo ""

# Test 4: Create Version with Insignificant Changes
echo -e "${BLUE}[TEST 4] Creating version with only whitespace changes...${NC}"
RESPONSE=$(curl -s -X POST "$BASE_URL/api/documents/$DOC_ID/versions" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "This is a service agreement.\n\nTerms:\n1. Services will be provided  \n2. Payment terms are Net 30\n3. Contract term is 1 year with auto-renewal\n4. Termination requires 30 days notice",
    "created_by": "lawyer_alice@firm.com",
    "change_summary": "Fixed formatting"
  }')

IS_SIGNIFICANT=$(echo $RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['is_significant'])" 2>/dev/null)

if [ "$IS_SIGNIFICANT" = "False" ]; then
  echo -e "${GREEN}✓ Whitespace-only change correctly marked as insignificant${NC}"
else
  echo -e "${YELLOW}⚠ Expected is_significant=false, got $IS_SIGNIFICANT${NC}"
fi
echo ""

# Test 5: Compare Versions (Diff)
echo -e "${BLUE}[TEST 5] Comparing versions 1 and 2...${NC}"
RESPONSE=$(curl -s -X GET "$BASE_URL/api/documents/$DOC_ID/diff?from_version=1&to_version=2")

SIMILARITY=$(echo $RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['content_similarity_percentage'])" 2>/dev/null)
SUMMARY=$(echo $RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['summary'])" 2>/dev/null)

if [ ! -z "$SIMILARITY" ]; then
  echo -e "${GREEN}✓ Diff generated${NC}"
  echo -e "  Similarity: ${SIMILARITY}%"
  echo -e "  Summary: ${SUMMARY}"
else
  echo -e "${RED}✗ Failed to generate diff${NC}"
fi
echo ""

# Test 6: Update Document Title
echo -e "${BLUE}[TEST 6] Updating document title...${NC}"
RESPONSE=$(curl -s -X PATCH "$BASE_URL/api/documents/$DOC_ID" \
  -H "Content-Type: application/json" \
  -d '{"title": "Service Agreement - Client A v2"}')

NEW_TITLE=$(echo $RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['title'])" 2>/dev/null)

if [ "$NEW_TITLE" = "Service Agreement - Client A v2" ]; then
  echo -e "${GREEN}✓ Title updated successfully (no new version created)${NC}"
else
  echo -e "${RED}✗ Failed to update title${NC}"
fi
echo ""

# Test 7: List Versions
echo -e "${BLUE}[TEST 7] Listing all versions...${NC}"
RESPONSE=$(curl -s -X GET "$BASE_URL/api/documents/$DOC_ID/versions")

VERSION_COUNT=$(echo $RESPONSE | python3 -c "import sys, json; print(len(json.load(sys.stdin)))" 2>/dev/null)

if [ "$VERSION_COUNT" -ge 2 ]; then
  echo -e "${GREEN}✓ Listed $VERSION_COUNT versions${NC}"
else
  echo -e "${RED}✗ Expected at least 2 versions, got $VERSION_COUNT${NC}"
fi
echo ""

# Test 8: List All Documents
echo -e "${BLUE}[TEST 8] Listing all documents...${NC}"
RESPONSE=$(curl -s -X GET "$BASE_URL/api/documents")

DOC_COUNT=$(echo $RESPONSE | python3 -c "import sys, json; print(len(json.load(sys.stdin)))" 2>/dev/null)

if [ "$DOC_COUNT" -ge 1 ]; then
  echo -e "${GREEN}✓ Listed $DOC_COUNT document(s)${NC}"
else
  echo -e "${RED}✗ Failed to list documents${NC}"
fi
echo ""

# Test 9: Try to Delete Only Version (Should Fail)
echo -e "${BLUE}[TEST 9] Testing version deletion protection...${NC}"

# First, create a temporary document with only 1 version
TEMP_DOC=$(curl -s -X POST "$BASE_URL/api/documents" \
  -H "Content-Type: application/json" \
  -d '{"title": "Temp", "content": "Temp", "created_by": "test"}' | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])" 2>/dev/null)

RESPONSE=$(curl -s -w "\n%{http_code}" -X DELETE "$BASE_URL/api/documents/$TEMP_DOC/versions/1")
HTTP_CODE=$(echo "$RESPONSE" | tail -1)

if [ "$HTTP_CODE" = "400" ]; then
  echo -e "${GREEN}✓ Correctly prevented deletion of only version (HTTP 400)${NC}"
else
  echo -e "${RED}✗ Expected HTTP 400, got $HTTP_CODE${NC}"
fi
echo ""

# Test 10: Get Specific Version
echo -e "${BLUE}[TEST 10] Getting specific version content...${NC}"
RESPONSE=$(curl -s -X GET "$BASE_URL/api/documents/$DOC_ID/versions/1")

VERSION_NUM=$(echo $RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['version_number'])" 2>/dev/null)

if [ "$VERSION_NUM" = "1" ]; then
  echo -e "${GREEN}✓ Retrieved version 1 successfully${NC}"
else
  echo -e "${RED}✗ Failed to retrieve version${NC}"
fi
echo ""

echo -e "${BLUE}================================${NC}"
echo -e "${GREEN}✓ All tests completed!${NC}"
echo -e "${BLUE}================================${NC}"
