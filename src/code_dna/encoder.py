"""
encoder.py — DNA 序列編碼器

將專案指標轉化為獨特的 DNA 鹼基序列（A、T、C、G）。
每個鹼基對應不同的程式碼特徵。
"""

import hashlib
import math
from typing import List, Tuple, Dict
from .scanner import ProjectMetrics


# DNA 鹼基對應的程式碼特性
# A (腺嘌呤) → 結構性元素（函式、類別）
# T (胸腺嘧啶) → 流程控制（迴圈、條件）
# C (胞嘧啶)   → 資料處理（匯入、變數操作）
# G (鳥嘌呤)   → 防禦機制（錯誤處理、註解）

BASE_PAIRS = {"A": "T", "T": "A", "C": "G", "G": "C"}
BASES = ["A", "T", "C", "G"]


def _normalize(value: float, min_val: float = 0, max_val: float = 100) -> float:
    """將數值正規化到 0~1 範圍"""
    if max_val == min_val:
        return 0.5
    return max(0, min(1, (value - min_val) / (max_val - min_val)))


def _metrics_to_vector(metrics: ProjectMetrics) -> List[float]:
    """將專案指標轉換為特徵向量"""
    return [
        _normalize(metrics.function_count, 0, 500),
        _normalize(metrics.class_count, 0, 200),
        _normalize(metrics.import_count, 0, 300),
        _normalize(metrics.control_flow_count, 0, 1000),
        _normalize(metrics.error_handling_count, 0, 200),
        _normalize(metrics.avg_indent_depth, 0, 10),
        _normalize(metrics.avg_line_length, 0, 120),
        _normalize(metrics.comment_ratio, 0, 1),
        _normalize(metrics.complexity_score, 0, 50),
        _normalize(metrics.file_count, 0, 500),
        _normalize(metrics.total_lines, 0, 50000),
        _normalize(len(metrics.languages), 0, 10),
    ]


def _vector_to_bases(vector: List[float], length: int = 64) -> str:
    """將特徵向量轉換為 DNA 鹼基序列"""
    # 使用向量的雜湊值作為種子，確保相同輸入產生相同序列
    vector_str = ",".join(f"{v:.6f}" for v in vector)
    seed = hashlib.sha256(vector_str.encode()).hexdigest()

    bases = []
    for i in range(length):
        # 結合雜湊值和特徵向量的加權
        hex_val = int(seed[i % len(seed)], 16)
        feature_idx = i % len(vector)
        feature_val = vector[feature_idx]

        # 根據特徵值的範圍選擇鹼基
        combined = (hex_val / 16 + feature_val) / 2
        if combined < 0.25:
            bases.append("A")
        elif combined < 0.50:
            bases.append("T")
        elif combined < 0.75:
            bases.append("C")
        else:
            bases.append("G")

    return "".join(bases)


def encode_project(metrics: ProjectMetrics, length: int = 64) -> str:
    """
    將專案指標編碼為 DNA 序列

    參數：
        metrics: 專案指標
        length: DNA 序列長度（預設 64）

    回傳：
        DNA 鹼基序列字串
    """
    vector = _metrics_to_vector(metrics)
    return _vector_to_bases(vector, length)


def get_complementary_strand(dna: str) -> str:
    """取得互補鏈"""
    return "".join(BASE_PAIRS.get(b, "N") for b in dna)


def compare_dna(dna1: str, dna2: str) -> Dict:
    """
    比較兩條 DNA 序列的相似度

    回傳包含多項比較指標的字典：
    - similarity: 整體相似度百分比
    - matching_bases: 匹配的鹼基數量
    - base_distribution_diff: 鹼基分布差異
    - longest_match: 最長連續匹配片段
    """
    min_len = min(len(dna1), len(dna2))
    max_len = max(len(dna1), len(dna2))

    if max_len == 0:
        return {"similarity": 100.0, "matching_bases": 0,
                "base_distribution_diff": 0.0, "longest_match": 0}

    # 逐位比較
    matches = sum(1 for i in range(min_len) if dna1[i] == dna2[i])

    # 最長連續匹配
    longest = 0
    current = 0
    for i in range(min_len):
        if dna1[i] == dna2[i]:
            current += 1
            longest = max(longest, current)
        else:
            current = 0

    # 鹼基分布差異
    def base_dist(dna):
        total = max(len(dna), 1)
        return {b: dna.count(b) / total for b in BASES}

    dist1 = base_dist(dna1)
    dist2 = base_dist(dna2)
    dist_diff = sum(abs(dist1[b] - dist2[b]) for b in BASES) / 4

    similarity = (matches / max_len) * 100

    return {
        "similarity": round(similarity, 2),
        "matching_bases": matches,
        "total_compared": min_len,
        "base_distribution_diff": round(dist_diff, 4),
        "longest_match": longest,
    }


def get_dna_stats(dna: str) -> Dict:
    """取得 DNA 序列的統計資訊"""
    total = max(len(dna), 1)
    return {
        "length": len(dna),
        "A_count": dna.count("A"),
        "T_count": dna.count("T"),
        "C_count": dna.count("C"),
        "G_count": dna.count("G"),
        "A_ratio": round(dna.count("A") / total, 4),
        "T_ratio": round(dna.count("T") / total, 4),
        "C_ratio": round(dna.count("C") / total, 4),
        "G_ratio": round(dna.count("G") / total, 4),
        "gc_content": round((dna.count("G") + dna.count("C")) / total, 4),
    }
