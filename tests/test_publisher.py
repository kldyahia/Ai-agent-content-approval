from pathlib import Path

from src.agent.publisher import publish_content
from src.schemas import Content, ContentStatus


def test_publisher_creates_markdown_file(tmp_path):
    content = Content(
        title="Aurora X3 Teaser",
        body="Feather-light design so you can stay ready for the moment.",
        tags=["social_media", "Aurora X3"],
        status=ContentStatus.APPROVED,
        revision_count=1,
    )

    output_path = publish_content(
        content,
        output_dir=tmp_path,
    )

    assert output_path.exists()
    assert output_path.is_file()
    assert output_path.suffix == ".md"


def test_publisher_returns_correct_path(tmp_path):
    content = Content(
        title="Aurora X3 Teaser",
        body="Feather-light design so you can stay ready.",
        tags=["social_media"],
        status=ContentStatus.APPROVED,
        revision_count=1,
    )

    output_path = publish_content(
        content,
        output_dir=tmp_path,
    )

    expected_path = tmp_path / "Aurora_X3_Teaser.md"

    assert output_path == expected_path


def test_publisher_writes_content(tmp_path):
    content = Content(
        title="Aurora X3 Teaser",
        body="Feather-light design so you can stay ready.",
        tags=["social_media", "Aurora X3"],
        status=ContentStatus.APPROVED,
        revision_count=1,
    )

    output_path = publish_content(
        content,
        output_dir=tmp_path,
    )

    markdown = output_path.read_text(encoding="utf-8")

    assert "# Aurora X3 Teaser" in markdown
    assert "Feather-light design so you can stay ready." in markdown
    assert "**Status:** approved" in markdown
    assert "**Revision:** 1" in markdown


def test_publisher_rejects_unapproved_content(tmp_path):
    content = Content(
        title="Aurora X3 Teaser",
        body="Draft content.",
        tags=["social_media"],
        status=ContentStatus.DRAFT,
    )

    try:
        publish_content(
            content,
            output_dir=tmp_path,
        )
        assert False, "Expected ValueError"
    except ValueError as error:
        assert "Only approved content can be published" in str(error)


from src.agent.nodes import publisher_node
from src.schemas import Content, ContentStatus


def test_publisher_node_sets_published_path(tmp_path, monkeypatch):
    content = Content(
        title="Aurora X3 Teaser",
        body="Feather-light design.",
        tags=["social_media"],
        status=ContentStatus.REVISION_REQUIRED,
        revision_count=1,
    )

    state = {
        "run_id": "test-run",
        "current_content": content,
    }

    def fake_publish_content(content):
        path = tmp_path / "Aurora_X3_Teaser.md"
        path.write_text("# Aurora X3 Teaser", encoding="utf-8")
        return path

    monkeypatch.setattr(
        "src.agent.nodes.publish_content",
        fake_publish_content,
    )

    result = publisher_node(state)

    assert result["current_content"].status == ContentStatus.APPROVED
    assert result["published_path"] == str(
        tmp_path / "Aurora_X3_Teaser.md"
    )
    assert Path(result["published_path"]).exists()        