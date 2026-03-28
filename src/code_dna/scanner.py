"""
scanner.py — 原始碼掃描器

遍歷目錄，收集原始碼檔案的結構化指標。
"""

import os
import re
import math
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict, Optional

# 支援的副檔名對應語言
LANGUAGE_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".jsx": "javascript",
    ".tsx": "typescript",
    ".go": "go",
    ".rs": "rust",
    ".rb": "ruby",
    ".java": "java",
    ".c": "c",
    ".cpp": "cpp",
    ".h": "c",
    ".hpp": "cpp",
    ".cs": "csharp",
    ".php": "php",
    ".swift": "swift",
    ".kt": "kotlin",
    ".sh": "shell",
    ".bash": "shell",
    ".lua": "lua",
    ".r": "r",
    ".R": "r",
}

# 各語言的關鍵結構模式
PATTERNS = {
    "function_def": [
        r"\bdef\s+\w+",                    # Python
        r"\bfunction\s+\w+",               # JS/PHP
        r"\bfunc\s+\w+",                   # Go
        r"\bfn\s+\w+",                     # Rust
        r"(public|private|protected)?\s*(static\s+)?\w+\s+\w+\s*\(",  # Java/C#
    ],
    "class_def": [
        r"\bclass\s+\w+",
        r"\bstruct\s+\w+",
        r"\benum\s+\w+",
        r"\binterface\s+\w+",
        r"\btrait\s+\w+",
    ],
    "import_stmt": [
        r"\bimport\s+",
        r"\bfrom\s+\w+\s+import",
        r"\brequire\s*\(",
        r"\buse\s+\w+",
        r"#include\s+",
    ],
    "control_flow": [
        r"\bif\s+",
        r"\belse\s+",
        r"\bfor\s+",
        r"\bwhile\s+",
        r"\bmatch\s+",
        r"\bswitch\s+",
    ],
    "error_handling": [
        r"\btry\s*[:{]",
        r"\bcatch\s*\(",
        r"\bexcept\s+",
        r"\braise\s+",
        r"\bthrow\s+",
        r"\bpanic!\s*\(",
    ],
    "comment": [
        r"^\s*#(?!include|!)",
        r"^\s*//",
        r"^\s*/\*",
        r'^\s*"""',
        r"^\s*'''",
    ],
}


@dataclass
class FileMetrics:
    """單一檔案的結構指標"""
    path: str
    language: str
    total_lines: int = 0
    code_lines: int = 0
    blank_lines: int = 0
    comment_lines: int = 0
    function_count: int = 0
    class_count: int = 0
    import_count: int = 0
    control_flow_count: int = 0
    error_handling_count: int = 0
    max_indent_depth: int = 0
    avg_line_length: float = 0.0
    char_frequency: Dict[str, int] = field(default_factory=dict)


@dataclass
class ProjectMetrics:
    """整個專案的彙總指標"""
    root_path: str
    file_count: int = 0
    total_lines: int = 0
    languages: Dict[str, int] = field(default_factory=dict)
    function_count: int = 0
    class_count: int = 0
    import_count: int = 0
    control_flow_count: int = 0
    error_handling_count: int = 0
    avg_indent_depth: float = 0.0
    avg_line_length: float = 0.0
    comment_ratio: float = 0.0
    complexity_score: float = 0.0
    files: List[FileMetrics] = field(default_factory=list)


def _count_patterns(content: str, pattern_group: str) -> int:
    """計算內容中符合特定模式群組的次數"""
    count = 0
    for pattern in PATTERNS.get(pattern_group, []):
        count += len(re.findall(pattern, content, re.MULTILINE))
    return count


def _get_max_indent(lines: List[str]) -> int:
    """取得最大縮排深度"""
    max_depth = 0
    for line in lines:
        if line.strip():
            spaces = len(line) - len(line.lstrip())
            # 以 4 個空格或 1 個 tab 為一層
            depth = spaces // 4 if "\t" not in line else line.count("\t")
            max_depth = max(max_depth, depth)
    return max_depth


def _char_frequency(content: str) -> Dict[str, int]:
    """統計特殊字元頻率（用於 DNA 編碼）"""
    special_chars = "(){}[]<>;:,.=+-*/%&|^~!?@#$_"
    freq = {}
    for ch in special_chars:
        c = content.count(ch)
        if c > 0:
            freq[ch] = c
    return freq


def scan_file(filepath: str) -> Optional[FileMetrics]:
    """掃描單一檔案並回傳其結構指標"""
    path = Path(filepath)
    ext = path.suffix.lower()

    if ext not in LANGUAGE_MAP:
        return None

    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
    except (OSError, IOError):
        return None

    lines = content.split("\n")
    code_lines = [l for l in lines if l.strip() and not re.match(r"^\s*(#|//|/\*|\*|'''|\"\"\")", l)]
    blank_lines = [l for l in lines if not l.strip()]
    comment_lines_count = _count_patterns(content, "comment")

    line_lengths = [len(l) for l in lines if l.strip()]
    avg_len = sum(line_lengths) / max(len(line_lengths), 1)

    return FileMetrics(
        path=str(path),
        language=LANGUAGE_MAP[ext],
        total_lines=len(lines),
        code_lines=len(code_lines),
        blank_lines=len(blank_lines),
        comment_lines=comment_lines_count,
        function_count=_count_patterns(content, "function_def"),
        class_count=_count_patterns(content, "class_def"),
        import_count=_count_patterns(content, "import_stmt"),
        control_flow_count=_count_patterns(content, "control_flow"),
        error_handling_count=_count_patterns(content, "error_handling"),
        max_indent_depth=_get_max_indent(lines),
        avg_line_length=round(avg_len, 2),
        char_frequency=_char_frequency(content),
    )


def scan_project(root_path: str, exclude_dirs: Optional[List[str]] = None) -> ProjectMetrics:
    """掃描整個專案目錄並彙總指標"""
    if exclude_dirs is None:
        exclude_dirs = [
            ".git", "node_modules", "__pycache__", ".venv", "venv",
            "dist", "build", ".tox", ".mypy_cache", "target",
        ]

    project = ProjectMetrics(root_path=root_path)
    all_indent_depths = []
    all_line_lengths = []
    total_comment_lines = 0
    total_code_lines = 0

    for dirpath, dirnames, filenames in os.walk(root_path):
        # 排除不需要的目錄
        dirnames[:] = [d for d in dirnames if d not in exclude_dirs]

        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            metrics = scan_file(filepath)

            if metrics is None:
                continue

            project.files.append(metrics)
            project.file_count += 1
            project.total_lines += metrics.total_lines
            project.function_count += metrics.function_count
            project.class_count += metrics.class_count
            project.import_count += metrics.import_count
            project.control_flow_count += metrics.control_flow_count
            project.error_handling_count += metrics.error_handling_count

            lang = metrics.language
            project.languages[lang] = project.languages.get(lang, 0) + metrics.total_lines

            all_indent_depths.append(metrics.max_indent_depth)
            all_line_lengths.append(metrics.avg_line_length)
            total_comment_lines += metrics.comment_lines
            total_code_lines += metrics.code_lines

    if all_indent_depths:
        project.avg_indent_depth = round(
            sum(all_indent_depths) / len(all_indent_depths), 2
        )
    if all_line_lengths:
        project.avg_line_length = round(
            sum(all_line_lengths) / len(all_line_lengths), 2
        )
    if total_code_lines > 0:
        project.comment_ratio = round(total_comment_lines / total_code_lines, 4)

    # 複雜度評分：綜合各項指標
    project.complexity_score = round(
        math.log2(max(project.function_count, 1)) * 2
        + math.log2(max(project.class_count, 1)) * 1.5
        + math.log2(max(project.control_flow_count, 1)) * 1.8
        + project.avg_indent_depth * 0.5
        + math.log2(max(project.error_handling_count, 1)) * 1.2,
        2,
    )

    return project
