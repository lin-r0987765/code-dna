"""exporter 模組的測試"""

import json
import pytest
from code_dna.scanner import ProjectMetrics
from code_dna.exporter import to_json, to_text_report


@pytest.fixture
def mock_data():
    metrics = ProjectMetrics(
        root_path="/test/project",
        file_count=5,
        total_lines=800,
        languages={"python": 600, "javascript": 200},
        function_count=20,
        class_count=3,
        import_count=15,
        control_flow_count=25,
        error_handling_count=5,
        avg_indent_depth=2.5,
        avg_line_length=30.0,
        comment_ratio=0.1,
        complexity_score=12.0,
    )
    dna = "ATCGATCGATCGATCG"
    return metrics, dna


class TestJsonExport:
    def test_valid_json(self, mock_data):
        metrics, dna = mock_data
        result = to_json(metrics, dna)
        data = json.loads(result)
        assert "project" in data
        assert "dna" in data
        assert data["dna"]["sequence"] == dna

    def test_file_output(self, mock_data, tmp_path):
        metrics, dna = mock_data
        filepath = str(tmp_path / "report.json")
        to_json(metrics, dna, filepath)

        with open(filepath, encoding="utf-8") as f:
            data = json.load(f)
        assert data["project"]["file_count"] == 5

    def test_contains_all_fields(self, mock_data):
        metrics, dna = mock_data
        data = json.loads(to_json(metrics, dna))
        assert "generated_at" in data
        assert "structure" in data
        assert data["structure"]["functions"] == 20


class TestTextReport:
    def test_contains_key_info(self, mock_data):
        metrics, dna = mock_data
        report = to_text_report(metrics, dna)
        assert "CODE-DNA" in report
        assert "/test/project" in report
        assert dna in report
        assert "函式數量" in report
