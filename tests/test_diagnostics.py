"""Basic service tests for Mason Command Center diagnostics."""

from app.services.diagnostics_service import DiagnosticsService


def test_diagnostics_return_results():
    results = DiagnosticsService.run_all()
    assert results
    assert any(result.name == "Application" for result in results)
