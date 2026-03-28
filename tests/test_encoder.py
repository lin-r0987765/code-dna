"""encoder 模組的測試"""

import pytest
from code_dna.scanner import ProjectMetrics
from code_dna.encoder import (
    encode_project, get_complementary_strand, compare_dna,
    get_dna_stats, BASE_PAIRS,
)


@pytest.fixture
def mock_metrics():
    """建立模擬的專案指標"""
    return ProjectMetrics(
        root_path="/fake/project",
        file_count=10,
        total_lines=1500,
        languages={"python": 1000, "javascript": 500},
        function_count=45,
        class_count=8,
        import_count=30,
        control_flow_count=60,
        error_handling_count=12,
        avg_indent_depth=3.5,
        avg_line_length=35.2,
        comment_ratio=0.15,
        complexity_score=18.5,
    )


class TestEncodeProject:
    def test_produces_valid_dna(self, mock_metrics):
        dna = encode_project(mock_metrics)
        assert len(dna) == 64
        assert all(b in "ATCG" for b in dna)

    def test_custom_length(self, mock_metrics):
        dna = encode_project(mock_metrics, length=128)
        assert len(dna) == 128

    def test_deterministic(self, mock_metrics):
        """相同輸入應產生相同輸出"""
        dna1 = encode_project(mock_metrics)
        dna2 = encode_project(mock_metrics)
        assert dna1 == dna2

    def test_different_inputs_different_dna(self, mock_metrics):
        dna1 = encode_project(mock_metrics)
        mock_metrics.function_count = 200
        dna2 = encode_project(mock_metrics)
        assert dna1 != dna2


class TestComplementaryStrand:
    def test_basic_complement(self):
        assert get_complementary_strand("ATCG") == "TAGC"

    def test_all_bases(self):
        for base, complement in BASE_PAIRS.items():
            assert get_complementary_strand(base) == complement

    def test_double_complement_returns_original(self):
        dna = "ATCGGATC"
        assert get_complementary_strand(get_complementary_strand(dna)) == dna


class TestCompareDna:
    def test_identical_sequences(self):
        result = compare_dna("ATCGATCG", "ATCGATCG")
        assert result["similarity"] == 100.0
        assert result["matching_bases"] == 8

    def test_completely_different(self):
        result = compare_dna("AAAA", "TTTT")
        assert result["similarity"] == 0.0
        assert result["matching_bases"] == 0

    def test_partial_match(self):
        result = compare_dna("AATT", "AACG")
        assert 0 < result["similarity"] < 100
        assert result["matching_bases"] == 2

    def test_longest_match(self):
        result = compare_dna("AATCGG", "AATCTT")
        assert result["longest_match"] >= 3  # "AAT" 或更長

    def test_empty_sequences(self):
        result = compare_dna("", "")
        assert result["similarity"] == 100.0


class TestDnaStats:
    def test_basic_stats(self):
        stats = get_dna_stats("AATTCCGG")
        assert stats["length"] == 8
        assert stats["A_count"] == 2
        assert stats["T_count"] == 2
        assert stats["C_count"] == 2
        assert stats["G_count"] == 2
        assert stats["gc_content"] == 0.5

    def test_single_base(self):
        stats = get_dna_stats("AAAA")
        assert stats["A_ratio"] == 1.0
        assert stats["gc_content"] == 0.0
