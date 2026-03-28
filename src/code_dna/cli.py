"""
cli.py — 命令列介面

提供 code-dna 的所有終端機指令。
"""

import argparse
import sys
import os
from . import __version__
from .scanner import scan_project
from .encoder import encode_project, compare_dna
from .visualizer import (
    render_banner, render_helix, render_linear,
    render_stats_bar, render_comparison,
)
from .exporter import to_json, to_text_report


def cmd_scan(args):
    """掃描專案並產生 DNA"""
    path = os.path.abspath(args.path)

    if not os.path.isdir(path):
        print(f"錯誤: 找不到目錄 '{path}'", file=sys.stderr)
        sys.exit(1)

    print(render_banner())
    print(f"  🔬 正在掃描: {path}\n")

    metrics = scan_project(path)

    if metrics.file_count == 0:
        print("  ⚠️  沒有找到任何支援的原始碼檔案。")
        sys.exit(1)

    dna = encode_project(metrics, length=args.length)

    print(f"  📁 發現 {metrics.file_count} 個原始碼檔案")
    print(f"  📝 共 {metrics.total_lines} 行程式碼")
    langs = ", ".join(sorted(metrics.languages.keys()))
    print(f"  🌐 語言: {langs}")
    print(f"  ⚙️  複雜度: {metrics.complexity_score}\n")

    # 視覺化
    if args.view == "helix":
        print(render_helix(dna))
    elif args.view == "linear":
        print(render_linear(dna))
    else:
        print(render_linear(dna))

    print(render_stats_bar(dna))

    # 匯出
    if args.output:
        if args.output.endswith(".json"):
            to_json(metrics, dna, args.output)
            print(f"\n  💾 已匯出至: {args.output}")
        else:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(to_text_report(metrics, dna))
            print(f"\n  💾 已匯出至: {args.output}")

    # 輸出純序列（方便管道使用）
    if args.raw:
        print(f"\n{dna}")


def cmd_compare(args):
    """比較兩個專案的 DNA"""
    path1 = os.path.abspath(args.path1)
    path2 = os.path.abspath(args.path2)

    for p in [path1, path2]:
        if not os.path.isdir(p):
            print(f"錯誤: 找不到目錄 '{p}'", file=sys.stderr)
            sys.exit(1)

    print(render_banner())
    print(f"  🔬 正在分析兩個專案...\n")

    metrics1 = scan_project(path1)
    metrics2 = scan_project(path2)

    dna1 = encode_project(metrics1, length=args.length)
    dna2 = encode_project(metrics2, length=args.length)

    result = compare_dna(dna1, dna2)

    name1 = os.path.basename(path1) or path1
    name2 = os.path.basename(path2) or path2

    print(render_comparison(dna1, dna2, name1, name2, result))

    if args.output:
        import json
        data = {
            "project_a": {"path": path1, "dna": dna1},
            "project_b": {"path": path2, "dna": dna2},
            "comparison": result,
        }
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"\n  💾 比較結果已匯出至: {args.output}")


def cmd_identify(args):
    """辨識專案的「物種」（程式碼風格類型）"""
    path = os.path.abspath(args.path)

    if not os.path.isdir(path):
        print(f"錯誤: 找不到目錄 '{path}'", file=sys.stderr)
        sys.exit(1)

    metrics = scan_project(path)
    dna = encode_project(metrics)

    # 根據指標判斷「物種」
    species = _classify_species(metrics, dna)

    print(render_banner())
    print(f"  🧫 專案物種鑑定報告\n")
    print(f"  📂 專案: {path}")
    print(f"  🏷️  物種: {species['name']}")
    print(f"  📖 描述: {species['description']}")
    print(f"  🧬 特徵: {', '.join(species['traits'])}")
    print(f"  💪 優勢: {species['strength']}")
    print(f"  ⚠️  注意: {species['weakness']}")


def _classify_species(metrics, dna):
    """根據指標分類專案「物種」"""
    func_ratio = metrics.function_count / max(metrics.file_count, 1)
    class_ratio = metrics.class_count / max(metrics.file_count, 1)
    cf_ratio = metrics.control_flow_count / max(metrics.function_count, 1)

    if class_ratio > 3:
        return {
            "name": "🏰 企業巨獸 (Enterprise Behemoth)",
            "description": "高度物件導向的大型專案，類別層級深厚",
            "traits": ["深度繼承", "設計模式", "抽象層豐富"],
            "strength": "結構嚴謹，適合大團隊協作",
            "weakness": "可能過度工程化",
        }
    elif func_ratio > 10 and class_ratio < 1:
        return {
            "name": "🦊 函式狐狸 (Functional Fox)",
            "description": "以函式為核心的靈活專案",
            "traits": ["純函式", "組合性高", "狀態最小化"],
            "strength": "容易測試和推理",
            "weakness": "複雜邏輯可能需要更多函式組合",
        }
    elif metrics.comment_ratio > 0.3:
        return {
            "name": "📚 文獻學者 (Documentation Scholar)",
            "description": "註解詳盡的知識型專案",
            "traits": ["豐富註解", "自我文件化", "教學導向"],
            "strength": "新手友善，維護容易",
            "weakness": "註解可能與程式碼不同步",
        }
    elif metrics.avg_indent_depth > 5:
        return {
            "name": "🌊 深淵巨蟒 (Depth Serpent)",
            "description": "巢狀結構深邃的專案",
            "traits": ["深度巢狀", "複雜邏輯", "回呼地獄"],
            "strength": "處理複雜情境的能力強",
            "weakness": "可讀性可能需要改善",
        }
    elif metrics.error_handling_count > metrics.function_count * 0.5:
        return {
            "name": "🛡️ 防禦堡壘 (Defensive Fortress)",
            "description": "錯誤處理極為完善的穩健專案",
            "traits": ["健壯性高", "錯誤處理完善", "防禦式程式設計"],
            "strength": "穩定可靠，生產環境表現優異",
            "weakness": "程式碼可能顯得冗長",
        }
    elif metrics.file_count < 5 and metrics.total_lines < 500:
        return {
            "name": "🌱 種子精靈 (Seed Spirit)",
            "description": "小而精緻的微型專案",
            "traits": ["簡潔", "專注", "輕量"],
            "strength": "易於理解和部署",
            "weakness": "功能範圍有限",
        }
    else:
        return {
            "name": "🐉 通用龍族 (Universal Dragon)",
            "description": "均衡發展的全方位專案",
            "traits": ["均衡", "多功能", "適應性強"],
            "strength": "架構靈活，適合持續演進",
            "weakness": "可能缺乏明確的技術特色",
        }


def main():
    """主程式進入點"""
    parser = argparse.ArgumentParser(
        prog="code-dna",
        description="🧬 程式碼 DNA — 解碼你的程式碼基因",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
範例：
  code-dna scan ./my-project               掃描專案並產生 DNA
  code-dna scan ./my-project --view helix   以雙螺旋顯示
  code-dna scan ./my-project -o report.json 匯出 JSON
  code-dna compare ./proj-a ./proj-b        比較兩個專案
  code-dna identify ./my-project            辨識專案物種
        """,
    )
    parser.add_argument(
        "-V", "--version", action="version",
        version=f"code-dna {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", help="可用指令")

    # scan 子指令
    scan_parser = subparsers.add_parser("scan", help="掃描專案並產生 DNA 指紋")
    scan_parser.add_argument("path", help="專案目錄路徑")
    scan_parser.add_argument(
        "--view", choices=["helix", "linear"], default="linear",
        help="視覺化模式（預設: linear）",
    )
    scan_parser.add_argument(
        "--length", "-l", type=int, default=64,
        help="DNA 序列長度（預設: 64）",
    )
    scan_parser.add_argument(
        "--output", "-o", help="匯出檔案路徑（.json 或 .txt）",
    )
    scan_parser.add_argument(
        "--raw", action="store_true",
        help="輸出純 DNA 序列（方便管道使用）",
    )

    # compare 子指令
    compare_parser = subparsers.add_parser("compare", help="比較兩個專案的 DNA")
    compare_parser.add_argument("path1", help="第一個專案路徑")
    compare_parser.add_argument("path2", help="第二個專案路徑")
    compare_parser.add_argument(
        "--length", "-l", type=int, default=64,
        help="DNA 序列長度（預設: 64）",
    )
    compare_parser.add_argument(
        "--output", "-o", help="匯出比較結果（JSON）",
    )

    # identify 子指令
    identify_parser = subparsers.add_parser("identify", help="辨識專案的程式碼風格物種")
    identify_parser.add_argument("path", help="專案目錄路徑")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(0)

    commands = {
        "scan": cmd_scan,
        "compare": cmd_compare,
        "identify": cmd_identify,
    }

    commands[args.command](args)


if __name__ == "__main__":
    main()
