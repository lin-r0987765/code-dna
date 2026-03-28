"""scanner 模組的測試"""

import os
import tempfile
import pytest
from code_dna.scanner import scan_file, scan_project, LANGUAGE_MAP


@pytest.fixture
def sample_python_file(tmp_path):
    """建立一個範例 Python 檔案"""
    code = '''
import os
import sys
from pathlib import Path

class FileProcessor:
    """處理檔案的類別"""

    def __init__(self, root):
        self.root = root
        self.files = []

    def scan(self):
        for dirpath, _, filenames in os.walk(self.root):
            for f in filenames:
                if f.endswith(".py"):
                    self.files.append(os.path.join(dirpath, f))

    def process(self, filepath):
        try:
            with open(filepath) as fh:
                data = fh.read()
            if not data:
                raise ValueError("空檔案")
            return data
        except IOError as e:
            print(f"錯誤: {e}")
            return None

def helper():
    """輔助函式"""
    return 42
'''
    filepath = tmp_path / "sample.py"
    filepath.write_text(code, encoding="utf-8")
    return str(filepath)


@pytest.fixture
def sample_project(tmp_path):
    """建立一個範例專案目錄"""
    # Python 檔案
    py_file = tmp_path / "main.py"
    py_file.write_text("import os\n\ndef main():\n    print('hello')\n\nif __name__ == '__main__':\n    main()\n")

    # JS 檔案
    js_dir = tmp_path / "src"
    js_dir.mkdir()
    js_file = js_dir / "app.js"
    js_file.write_text("const express = require('express');\n\nfunction start() {\n  console.log('started');\n}\n")

    # 不支援的檔案（不應被掃描）
    txt_file = tmp_path / "notes.txt"
    txt_file.write_text("這只是筆記")

    return str(tmp_path)


class TestScanFile:
    def test_scan_python_file(self, sample_python_file):
        metrics = scan_file(sample_python_file)
        assert metrics is not None
        assert metrics.language == "python"
        assert metrics.total_lines > 0
        assert metrics.function_count >= 3  # __init__, scan, process, helper
        assert metrics.class_count >= 1
        assert metrics.import_count >= 2

    def test_scan_unsupported_file(self, tmp_path):
        txt = tmp_path / "readme.txt"
        txt.write_text("just text")
        assert scan_file(str(txt)) is None

    def test_scan_nonexistent_file(self):
        result = scan_file("/nonexistent/path/file.py")
        assert result is None

    def test_language_map_coverage(self):
        """確保語言對應表有合理的覆蓋"""
        assert ".py" in LANGUAGE_MAP
        assert ".js" in LANGUAGE_MAP
        assert ".ts" in LANGUAGE_MAP
        assert ".go" in LANGUAGE_MAP
        assert ".rs" in LANGUAGE_MAP
        assert len(LANGUAGE_MAP) >= 15


class TestScanProject:
    def test_scan_project_basic(self, sample_project):
        metrics = scan_project(sample_project)
        assert metrics.file_count == 2  # .py + .js
        assert metrics.total_lines > 0
        assert "python" in metrics.languages
        assert "javascript" in metrics.languages

    def test_scan_empty_directory(self, tmp_path):
        metrics = scan_project(str(tmp_path))
        assert metrics.file_count == 0
        assert metrics.total_lines == 0

    def test_excludes_directories(self, tmp_path):
        # 在 node_modules 中放檔案
        nm = tmp_path / "node_modules" / "pkg"
        nm.mkdir(parents=True)
        (nm / "index.js").write_text("module.exports = {}")

        # 正常檔案
        (tmp_path / "app.js").write_text("console.log('hi')")

        metrics = scan_project(str(tmp_path))
        assert metrics.file_count == 1  # 只有 app.js

    def test_complexity_score(self, sample_project):
        metrics = scan_project(sample_project)
        assert metrics.complexity_score >= 0
