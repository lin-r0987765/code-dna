"""
exporter.py — DNA 分析結果匯出模組

支援匯出為 JSON、純文字等格式。
"""

import json
from datetime import datetime
from typing import Dict, Optional
from .scanner import ProjectMetrics
from .encoder import get_dna_stats


def to_json(metrics: ProjectMetrics, dna: str, filepath: Optional[str] = None) -> str:
    """
    將分析結果匯出為 JSON 格式

    參數：
        metrics: 專案指標
        dna: DNA 序列
        filepath: 如有指定，會寫入檔案

    回傳：
        JSON 字串
    """
    stats = get_dna_stats(dna)

    data = {
        "generated_at": datetime.now().isoformat(),
        "project": {
            "root": metrics.root_path,
            "file_count": metrics.file_count,
            "total_lines": metrics.total_lines,
            "languages": metrics.languages,
            "complexity_score": metrics.complexity_score,
        },
        "structure": {
            "functions": metrics.function_count,
            "classes": metrics.class_count,
            "imports": metrics.import_count,
            "control_flow": metrics.control_flow_count,
            "error_handling": metrics.error_handling_count,
            "avg_indent_depth": metrics.avg_indent_depth,
            "avg_line_length": metrics.avg_line_length,
            "comment_ratio": metrics.comment_ratio,
        },
        "dna": {
            "sequence": dna,
            "stats": stats,
        },
    }

    json_str = json.dumps(data, ensure_ascii=False, indent=2)

    if filepath:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(json_str)

    return json_str


def to_text_report(metrics: ProjectMetrics, dna: str) -> str:
    """產生純文字報告"""
    stats = get_dna_stats(dna)
    lang_str = ", ".join(
        f"{lang}({lines}行)" for lang, lines in
        sorted(metrics.languages.items(), key=lambda x: -x[1])
    )

    report = f"""
╔══════════════════════════════════════════════════╗
║            CODE-DNA 分析報告                      ║
╚══════════════════════════════════════════════════╝

▸ 專案路徑: {metrics.root_path}
▸ 檔案數量: {metrics.file_count}
▸ 總行數:   {metrics.total_lines}
▸ 語言分布: {lang_str}

▸ 結構分析:
  ├─ 函式數量:   {metrics.function_count}
  ├─ 類別數量:   {metrics.class_count}
  ├─ 匯入數量:   {metrics.import_count}
  ├─ 控制流程:   {metrics.control_flow_count}
  ├─ 錯誤處理:   {metrics.error_handling_count}
  ├─ 平均縮排:   {metrics.avg_indent_depth}
  ├─ 平均行長:   {metrics.avg_line_length}
  └─ 註解比率:   {metrics.comment_ratio:.2%}

▸ 複雜度評分: {metrics.complexity_score}

▸ DNA 序列 ({stats['length']} bp):
  {dna}

▸ 鹼基統計:
  A (結構): {stats['A_count']:>4} ({stats['A_ratio']:.1%})
  T (流程): {stats['T_count']:>4} ({stats['T_ratio']:.1%})
  C (資料): {stats['C_count']:>4} ({stats['C_ratio']:.1%})
  G (防禦): {stats['G_count']:>4} ({stats['G_ratio']:.1%})
  GC 含量:  {stats['gc_content']:.1%}
"""
    return report
