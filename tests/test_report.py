from app.report import Finding, markdown_draft, validate_finding


def test_missing_fields_are_flagged():
    warnings = validate_finding(Finding(title="Example"))
    assert any("target" in warning.lower() for warning in warnings)
    assert any("reproduction" in warning.lower() for warning in warnings)


def test_missing_steps_are_not_invented():
    report = markdown_draft(Finding(title="Example issue", summary="Supplied summary."))
    assert "Not provided." in report
    assert "Information to confirm" in report
    assert "Supplied summary." in report


def test_evidence_is_preserved():
    evidence = "Request ID: abc-123; response status: 403"
    assert evidence in markdown_draft(Finding(evidence=evidence))
