

from src.schemas import ContentStatus


from pathlib import Path


def test_full_workflow_approve_publishes(client):

    # 1. Create draft
    response = client.post(
        "/draft",
        json={
            "brief": (
                "Create a concise social media launch teaser "
                "for the Aurora X3 smartphone. "
                "Highlight its lightweight design."
            ),
            "content_type": "social_media_post",
        },
    )

    assert response.status_code == 200

    draft = response.json()

    workflow_id = draft["workflow_id"]

    assert draft["status"] == "draft"
    assert draft["content"] is not None

    # 2. Approve the draft
    response = client.post(
        "/revise",
        json={
            "workflow_id": workflow_id,
            "decision": "approve",
            "feedback": [],
        },
    )

    assert response.status_code == 200

    result = response.json()

    print("\n========== FINAL API RESULT ==========")
    print(result)
    print("======================================")

    # 3. Verify approval
    assert result["status"] == "approved"

    # 4. Verify publisher output
    assert result["published_path"] is not None

    published_path = Path(result["published_path"])

    assert published_path.exists()
    assert published_path.is_file()

    # 5. Verify published file
    content = published_path.read_text(
        encoding="utf-8"
    )

    assert "# " in content
    assert "**Status:** approved" in content