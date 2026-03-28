"""
visualizer.py — DNA 雙螺旋視覺化引擎

在終端機中繪製精美的 DNA 雙螺旋圖形。
"""

import math
from typing import Dict, Optional
from .encoder import BASE_PAIRS, get_dna_stats


# ANSI 色碼
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"

    # 鹼基顏色
    A = "\033[91m"   # 紅色 — 結構
    T = "\033[92m"   # 綠色 — 流程
    C = "\033[94m"   # 藍色 — 資料
    G = "\033[93m"   # 黃色 — 防禦

    # 骨架顏色
    BACKBONE = "\033[90m"  # 灰色
    BOND = "\033[37m"      # 白色

    # 標題
    TITLE = "\033[96m"     # 青色
    HEADER = "\033[95m"    # 紫色
    INFO = "\033[97m"      # 亮白色


BASE_COLORS = {
    "A": Colors.A,
    "T": Colors.T,
    "C": Colors.C,
    "G": Colors.G,
}

# 鹼基之間的氫鍵符號
BOND_SYMBOLS = {
    ("A", "T"): "══",
    ("T", "A"): "══",
    ("C", "G"): "≡≡",
    ("G", "C"): "≡≡",
}


def colorize_base(base: str) -> str:
    """為鹼基上色"""
    color = BASE_COLORS.get(base, Colors.RESET)
    return f"{color}{Colors.BOLD}{base}{Colors.RESET}"


def render_helix(dna: str, width: int = 40, amplitude: float = 12.0) -> str:
    """
    繪製 DNA 雙螺旋

    參數：
        dna: DNA 序列
        width: 顯示寬度
        amplitude: 螺旋振幅
    """
    lines = []
    center = width // 2
    complementary = "".join(BASE_PAIRS.get(b, "N") for b in dna)

    for i, (b1, b2) in enumerate(zip(dna, complementary)):
        # 計算正弦波位置（兩條鏈相位差 π）
        phase = i * 0.3
        x1 = int(center + amplitude * math.sin(phase))
        x2 = int(center + amplitude * math.sin(phase + math.pi))

        # 建立行
        row = list(" " * (width + 30))

        left_x = min(x1, x2)
        right_x = max(x1, x2)
        left_base = b1 if x1 <= x2 else b2
        right_base = b2 if x1 <= x2 else b1

        # 繪製兩條鏈之間的氫鍵（當兩條鏈靠近時才顯示）
        distance = abs(x2 - x1)
        if distance > 3:
            bond_char = "─"
            bond_color = Colors.DIM + Colors.BOND
            for x in range(left_x + 2, right_x - 1):
                if x < len(row):
                    row[x] = bond_char
            # 在中間放置鍵符號
            mid = (left_x + right_x) // 2
            bond_sym = BOND_SYMBOLS.get((left_base, right_base), "──")
            if mid > 0 and mid < len(row) - 1:
                row[mid] = "┼"

        # 放置鹼基
        if 0 <= left_x < len(row):
            row[left_x] = f"◀{left_base}▶"
        if 0 <= right_x < len(row):
            row[right_x] = f"◀{right_base}▶"

        # 組裝帶顏色的行
        line = ""
        skip = 0
        for j, ch in enumerate(row):
            if skip > 0:
                skip -= 1
                continue

            if ch.startswith("◀"):
                base_ch = ch[1]
                line += f"{Colors.BACKBONE}●{colorize_base(base_ch)}{Colors.BACKBONE}●{Colors.RESET}"
                skip = 2  # 跳過後面的字元
            elif ch == "┼":
                pair = BOND_SYMBOLS.get((left_base, right_base), "──")
                line += f"{Colors.BOND}{pair}{Colors.RESET}"
                skip = 1
            elif ch == "─":
                line += f"{Colors.DIM}·{Colors.RESET}"
            else:
                line += " "

        # 在右邊標注序列位置
        if i % 5 == 0:
            line += f"  {Colors.DIM}{i:>3}{Colors.RESET}"

        lines.append(line)

    return "\n".join(lines)


def render_linear(dna: str, line_width: int = 60) -> str:
    """
    繪製線性 DNA 序列（附帶互補鏈）

    ─── 5'→3' ───
      A  T  C  G  G  A  T  C ...
      ║  ║  ║  ║  ║  ║  ║  ║
      T  A  G  C  C  T  A  G ...
    ─── 3'→5' ───
    """
    complementary = "".join(BASE_PAIRS.get(b, "N") for b in dna)
    lines = []

    for start in range(0, len(dna), line_width):
        chunk = dna[start:start + line_width]
        comp_chunk = complementary[start:start + line_width]

        # 位置標記
        pos_str = f"{Colors.DIM}[{start + 1}..{start + len(chunk)}]{Colors.RESET}"

        # 方向標記
        header = f"{Colors.BACKBONE}{'─' * 3} 5'→3' {'─' * (len(chunk) * 3 - 8)}{Colors.RESET}  {pos_str}"

        # 上鏈
        top = "  " + " ".join(colorize_base(b) for b in chunk)

        # 氫鍵
        bonds = "  " + " ".join(
            f"{Colors.BOND}║{Colors.RESET}" for _ in chunk
        )

        # 下鏈（互補）
        bottom = "  " + " ".join(colorize_base(b) for b in comp_chunk)

        # 底部方向標記
        footer = f"{Colors.BACKBONE}{'─' * 3} 3'→5' {'─' * (len(chunk) * 3 - 8)}{Colors.RESET}"

        lines.extend([header, top, bonds, bottom, footer, ""])

    return "\n".join(lines)


def render_stats_bar(dna: str) -> str:
    """繪製 DNA 統計資訊長條圖"""
    stats = get_dna_stats(dna)
    bar_width = 30

    lines = [
        f"\n{Colors.HEADER}{'═' * 50}",
        f"  📊 DNA 序列統計",
        f"{'═' * 50}{Colors.RESET}\n",
        f"  序列長度: {Colors.BOLD}{stats['length']}{Colors.RESET} bp",
        f"  GC 含量:  {Colors.BOLD}{stats['gc_content'] * 100:.1f}%{Colors.RESET}\n",
    ]

    for base in ["A", "T", "C", "G"]:
        count = stats[f"{base}_count"]
        ratio = stats[f"{base}_ratio"]
        filled = int(ratio * bar_width)
        bar = "█" * filled + "░" * (bar_width - filled)
        color = BASE_COLORS[base]
        lines.append(
            f"  {color}{Colors.BOLD}{base}{Colors.RESET} "
            f"{color}{bar}{Colors.RESET} "
            f"{count:>4} ({ratio * 100:>5.1f}%)"
        )

    # 圖例
    lines.extend([
        f"\n{Colors.DIM}  圖例:",
        f"  {Colors.A}■ A{Colors.RESET}{Colors.DIM} 結構（函式/類別）  "
        f"{Colors.T}■ T{Colors.RESET}{Colors.DIM} 流程（迴圈/條件）",
        f"  {Colors.C}■ C{Colors.RESET}{Colors.DIM} 資料（匯入/運算）  "
        f"{Colors.G}■ G{Colors.RESET}{Colors.DIM} 防禦（錯誤處理/註解）{Colors.RESET}",
    ])

    return "\n".join(lines)


def render_comparison(dna1: str, dna2: str, name1: str, name2: str,
                      comparison: Dict) -> str:
    """繪製兩條 DNA 的比較結果"""
    sim = comparison["similarity"]

    # 根據相似度選擇 emoji 和顏色
    if sim >= 80:
        emoji = "🧬"
        verdict = "高度相似 — 可能是同一族系"
        color = Colors.A
    elif sim >= 50:
        emoji = "🔬"
        verdict = "部分相似 — 有共同特徵"
        color = Colors.G
    elif sim >= 30:
        emoji = "🌱"
        verdict = "低度相似 — 不同物種"
        color = Colors.C
    else:
        emoji = "💫"
        verdict = "極度不同 — 完全不同的生命體"
        color = Colors.T

    # 相似度長條
    bar_width = 40
    filled = int(sim / 100 * bar_width)
    bar = "█" * filled + "░" * (bar_width - filled)

    lines = [
        f"\n{Colors.HEADER}{'═' * 55}",
        f"  {emoji} DNA 比較報告",
        f"{'═' * 55}{Colors.RESET}\n",
        f"  專案 A: {Colors.BOLD}{name1}{Colors.RESET}",
        f"  專案 B: {Colors.BOLD}{name2}{Colors.RESET}\n",
        f"  相似度: {color}{bar}{Colors.RESET} {Colors.BOLD}{sim:.1f}%{Colors.RESET}",
        f"  匹配鹼基: {comparison['matching_bases']}/{comparison['total_compared']}",
        f"  最長連續匹配: {comparison['longest_match']} bp",
        f"  分布差異: {comparison['base_distribution_diff']:.4f}\n",
        f"  {color}{Colors.BOLD}判定: {verdict}{Colors.RESET}",
    ]

    # 序列對比（前 40 個鹼基）
    preview_len = min(40, len(dna1), len(dna2))
    lines.append(f"\n  {Colors.DIM}序列對比（前 {preview_len} bp）:{Colors.RESET}")

    top = "  "
    mid = "  "
    bot = "  "
    for i in range(preview_len):
        b1 = dna1[i] if i < len(dna1) else " "
        b2 = dna2[i] if i < len(dna2) else " "
        top += colorize_base(b1)
        bot += colorize_base(b2)
        mid += f"{Colors.BOLD}│{Colors.RESET}" if b1 == b2 else f"{Colors.DIM}·{Colors.RESET}"

    lines.extend([top, mid, bot])

    return "\n".join(lines)


def render_banner() -> str:
    """繪製程式橫幅"""
    banner = f"""
{Colors.TITLE}{Colors.BOLD}
     ██████╗ ██████╗ ██████╗ ███████╗    ██████╗ ███╗   ██╗ █████╗
    ██╔════╝██╔═══██╗██╔══██╗██╔════╝    ██╔══██╗████╗  ██║██╔══██╗
    ██║     ██║   ██║██║  ██║█████╗█████╗██║  ██║██╔██╗ ██║███████║
    ██║     ██║   ██║██║  ██║██╔══╝╚════╝██║  ██║██║╚██╗██║██╔══██║
    ╚██████╗╚██████╔╝██████╔╝███████╗    ██████╔╝██║ ╚████║██║  ██║
     ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝    ╚═════╝ ╚═╝  ╚═══╝╚═╝  ╚═╝
{Colors.RESET}
{Colors.DIM}    解碼你的程式碼基因 — 每個專案都有獨特的 DNA 🧬{Colors.RESET}
"""
    return banner
