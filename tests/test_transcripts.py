from openhandoff.transcripts import import_transcript, read_transcript


def test_read_and_import_codex_messages(tmp_path):
    transcript = tmp_path / "rollout.jsonl"
    transcript.write_text(
        "\n".join(
            [
                '{"type":"event_msg","payload":{"type":"user_message","message":"Use SQLite"}}',
                '{"type":"event_msg","payload":{"type":"agent_message","message":"Next step: add MCP"}}',
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    assert read_transcript(transcript) == [("User", "Use SQLite"), ("Assistant", "Next step: add MCP")]
    output = import_transcript(transcript, tmp_path / ".context", title="Imported")
    assert output.name == "CONTEXT.md"
    content = output.read_text(encoding="utf-8")
    assert "Use SQLite" in content
    assert "add MCP" in content
