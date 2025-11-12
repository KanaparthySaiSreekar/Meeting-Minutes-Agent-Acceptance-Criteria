"""
Smoke test for Meeting Minutes Agent.

Tests the complete flow:
1. Create meeting
2. Summarize meeting
3. Verify two action items created
4. Toggle one action item to Done
"""
import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from backend.main import app
from backend.database import Base, engine

# Sample transcript for testing
SAMPLE_TRANSCRIPT = """
Team Meeting - Q1 Planning
January 15, 2025

Attendees: Sarah Johnson (Product Manager), Michael Chen (Engineering Lead), Emma Williams (Designer)

Sarah: Good morning everyone. Let's discuss our Q1 priorities. We need to launch the new dashboard feature by March 15th.

Michael: That timeline is tight but doable. We'll need to finalize the API design by end of this week. I'll take ownership of that.

Emma: I can have the mockups ready by next Wednesday for review. We should also consider the mobile responsive design.

Sarah: Excellent. Let's make a decision here - we're going green light on the dashboard project. Michael, you'll lead the backend work, and Emma will handle all design aspects.

Michael: Agreed. I'll also need to coordinate with the DevOps team about deployment. Let's schedule that for next Friday.

Sarah: One more thing - we need to update our documentation. Emma, can you work with the tech writing team on that?

Emma: Sure, I'll reach out to them by tomorrow.

Sarah: Great. To summarize our decisions:
1. Dashboard feature is approved for Q1
2. March 15th is our launch date
3. Michael leads backend, Emma leads design

Action items:
- Michael: Finalize API design by Friday
- Emma: Mockups ready by next Wednesday
- Emma: Coordinate with tech writing team by tomorrow
- Michael: Schedule DevOps meeting for next Friday

Meeting adjourned.
"""


@pytest.fixture
def client():
    """Create a test client with a fresh database."""
    # Create tables
    Base.metadata.create_all(bind=engine)

    with TestClient(app) as test_client:
        yield test_client

    # Clean up
    Base.metadata.drop_all(bind=engine)


def test_complete_flow(client):
    """
    Smoke test: Create meeting → Summarize → Verify action items → Toggle one to Done
    """

    # Step 1: Create meeting
    print("\n1. Creating meeting...")
    create_response = client.post(
        "/api/meetings",
        json={
            "title": "Q1 Planning Meeting",
            "transcript": SAMPLE_TRANSCRIPT
        }
    )

    assert create_response.status_code == 201, f"Failed to create meeting: {create_response.text}"
    meeting = create_response.json()
    meeting_id = meeting["id"]
    print(f"   ✓ Meeting created with ID: {meeting_id}")

    # Step 2: Summarize meeting
    print("\n2. Generating summary...")
    import time
    start_time = time.time()

    summarize_response = client.post(f"/api/meetings/{meeting_id}/summarize")

    elapsed = time.time() - start_time
    print(f"   ✓ Summarization completed in {elapsed:.2f} seconds")

    # Verify performance requirement (≤6 seconds)
    assert elapsed <= 6.0, f"Summarization took {elapsed:.2f}s, expected ≤6s"

    assert summarize_response.status_code == 200, f"Failed to summarize: {summarize_response.text}"
    summary = summarize_response.json()

    # Verify summary structure
    assert "summary" in summary
    assert "decisions" in summary
    assert "action_items" in summary

    print(f"   ✓ Summary: {summary['summary'][:100]}...")
    print(f"   ✓ Decisions found: {len(summary['decisions'])}")
    print(f"   ✓ Action items found: {len(summary['action_items'])}")

    # Step 3: Verify at least two action items were created
    print("\n3. Verifying action items...")
    action_items_response = client.get(f"/api/action-items?meeting_id={meeting_id}")
    assert action_items_response.status_code == 200

    action_items = action_items_response.json()
    assert len(action_items) >= 2, f"Expected at least 2 action items, got {len(action_items)}"

    for item in action_items:
        print(f"   • {item['description']}")
        if item['owner']:
            print(f"     Owner: {item['owner']}")
        if item['due_hint']:
            print(f"     Due: {item['due_hint']}")

    # Step 4: Toggle first action item to Done
    print("\n4. Marking first action item as Done...")
    first_item_id = action_items[0]["id"]

    toggle_response = client.patch(f"/api/action-items/{first_item_id}/toggle")
    assert toggle_response.status_code == 200

    updated_item = toggle_response.json()
    assert updated_item["is_done"] is True, "Action item should be marked as done"
    print(f"   ✓ Action item #{first_item_id} marked as Done")

    # Step 5: Verify persistence - fetch action item again
    print("\n5. Verifying persistence...")
    verify_response = client.get(f"/api/action-items/{first_item_id}")
    assert verify_response.status_code == 200

    verified_item = verify_response.json()
    assert verified_item["is_done"] is True, "Action item status should persist"
    print(f"   ✓ Action item status persisted correctly")

    # Step 6: Verify meeting can be retrieved with action items
    print("\n6. Retrieving meeting with action items...")
    meeting_response = client.get(f"/api/meetings/{meeting_id}")
    assert meeting_response.status_code == 200

    full_meeting = meeting_response.json()
    assert len(full_meeting["action_items"]) >= 2
    assert full_meeting["summary"] is not None
    print(f"   ✓ Meeting retrieved successfully with {len(full_meeting['action_items'])} action items")

    print("\n✅ All smoke tests passed!")


def test_error_handling_empty_transcript(client):
    """Test that empty transcript is rejected."""
    response = client.post(
        "/api/meetings",
        json={
            "title": "Test Meeting",
            "transcript": ""
        }
    )

    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


def test_error_handling_too_long_transcript(client):
    """Test that overly long transcript is rejected."""
    long_transcript = "word " * 20000  # ~100k characters

    response = client.post(
        "/api/meetings",
        json={
            "title": "Test Meeting",
            "transcript": long_transcript
        }
    )

    assert response.status_code == 400
    assert "too long" in response.json()["detail"].lower()


def test_crud_operations(client):
    """Test CRUD operations on meetings and action items."""

    # Create
    response = client.post(
        "/api/meetings",
        json={"title": "Test", "transcript": "Test transcript"}
    )
    assert response.status_code == 201
    meeting_id = response.json()["id"]

    # Read
    response = client.get(f"/api/meetings/{meeting_id}")
    assert response.status_code == 200

    # Update
    response = client.put(
        f"/api/meetings/{meeting_id}",
        json={"title": "Updated Test"}
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Updated Test"

    # Delete
    response = client.delete(f"/api/meetings/{meeting_id}")
    assert response.status_code == 204

    # Verify deleted
    response = client.get(f"/api/meetings/{meeting_id}")
    assert response.status_code == 404


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
