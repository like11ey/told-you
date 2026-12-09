#!/usr/bin/env python3
"""Deterministic SVG diagram generator for Told You (v0.8.0) using only the Python stdlib."""

from __future__ import annotations

from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

PALETTE = {
    "ink": "#233044",
    "muted": "#667085",
    "line": "#D9E1F2",
    "bg_top": "#F8FAFF",
    "bg_bottom": "#EEF3FF",
    "white": "#FFFFFF",
    "blue": "#DDEBFF",
    "blue_accent": "#7AA7FF",
    "purple": "#E9DFFF",
    "purple_accent": "#9D7BFF",
    "green": "#DFF7EA",
    "green_accent": "#58C58A",
    "coral": "#FFE1E1",
    "coral_accent": "#FF8A8A",
    "amber": "#FFE9C7",
    "amber_accent": "#FFB552",
    "slate_bg": "#1E293B",
}


def attrs(**kwargs: object) -> str:
    return " ".join(
        f'{k.replace("_", "-")}="{escape(str(v), quote=True)}"'
        for k, v in kwargs.items()
        if v is not None
    )


def text(
    x: float,
    y: float,
    content: str,
    size: int = 16,
    weight: int = 500,
    fill: str | None = None,
    anchor: str = "start",
    cls: str | None = None,
) -> str:
    return (
        f'<text {attrs(x=x, y=y, font_size=size, font_weight=weight, fill=fill or PALETTE["ink"], text_anchor=anchor, **({"class": cls} if cls else {}))}>'
        f"{escape(content)}</text>"
    )


def rect(
    x: float,
    y: float,
    w: float,
    h: float,
    fill: str,
    stroke: str | None = None,
    r: int = 18,
    width: float = 1.4,
    shadow: bool = False,
) -> str:
    extra = ' filter="url(#softShadow)"' if shadow else ""
    return f'<rect {attrs(x=x, y=y, width=w, height=h, rx=r, fill=fill, stroke=stroke or PALETTE["line"], stroke_width=width)}{extra}/>'


def circle(
    cx: float,
    cy: float,
    r: float,
    fill: str,
    stroke: str | None = None,
    width: float = 1.6,
    shadow: bool = False,
) -> str:
    extra = ' filter="url(#softShadow)"' if shadow else ""
    return f'<circle {attrs(cx=cx, cy=cy, r=r, fill=fill, stroke=stroke or PALETTE["line"], stroke_width=width)}{extra}/>'


def line(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color: str = "#8EA0C5",
    width: float = 2.2,
    arrow: bool = True,
) -> str:
    marker = ' marker-end="url(#arrow)"' if arrow else ""
    return f'<line {attrs(x1=x1, y1=y1, x2=x2, y2=y2, stroke=color, stroke_width=width, stroke_linecap="round")}{marker}/>'


def path(
    d: str,
    color: str = "#8EA0C5",
    width: float = 2.4,
    arrow: bool = False,
    dash: str | None = None,
) -> str:
    marker = ' marker-end="url(#arrow)"' if arrow else ""
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{marker}{dash_attr}/>'


def svg_wrap(width: int, height: int, body: list[str]) -> str:
    header = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">
<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="#8EA0C5"/>
  </marker>
  <filter id="softShadow" x="-15%" y="-20%" width="130%" height="145%">
    <feDropShadow dx="0" dy="8" stdDeviation="8" flood-color="#2F3A5F" flood-opacity="0.10"/>
  </filter>
  <linearGradient id="bg" x1="0" x2="1" y1="0" y2="1">
    <stop offset="0%" stop-color="{PALETTE['bg_top']}"/>
    <stop offset="100%" stop-color="{PALETTE['bg_bottom']}"/>
  </linearGradient>
</defs>
<rect width="{width}" height="{height}" fill="url(#bg)"/>
<style>
  text {{ font-family: "Noto Sans CJK SC", "Noto Sans SC", "Microsoft YaHei", "PingFang SC", Arial, sans-serif; }}
  .mono {{ font-family: "JetBrains Mono", Consolas, monospace; }}
</style>"""
    return "\n".join([header, *body, "</svg>\n"])


def build_hero() -> str:
    w, h = 1400, 620
    body = [
        '<path d="M760 0 C930 90 880 240 1070 285 C1210 318 1280 215 1400 250 V0 Z" fill="#E6EEFF" opacity="0.75"/>',
        '<path d="M840 620 C930 500 1060 540 1150 425 C1235 310 1300 370 1400 325 V620 Z" fill="#EFE8FF" opacity="0.70"/>',
        # Left text block
        text(72, 92, "跨 AGENT AI 协作元教练 · v1.0.0", size=16, weight=800, fill=PALETTE["purple_accent"]),
        text(72, 162, "把模糊想法说透，", size=44, weight=900),
        text(72, 222, "把每次纠偏留下来", size=44, weight=900),
        text(72, 272, "Process-First 元教练：教人定问题、写承重提示词、管上下文与反幻觉验真。", size=18, weight=500, fill=PALETTE["muted"]),
        # 3 pills
        rect(72, 312, 146, 42, PALETTE["blue"], PALETTE["blue"], r=21),
        text(145, 339, "先赢第一仗", size=14, weight=700, anchor="middle"),
        rect(234, 312, 158, 42, PALETTE["purple"], PALETTE["purple"], r=21),
        text(313, 339, "阶段感知伴学", size=14, weight=700, anchor="middle"),
        rect(408, 312, 158, 42, PALETTE["green"], PALETTE["green"], r=21),
        text(487, 339, "7 天回溯体检", size=14, weight=700, anchor="middle"),
        # Bottom summary card
        rect(72, 418, 635, 108, PALETTE["white"], PALETTE["line"], r=24, shadow=True),
        circle(118, 472, 20, PALETTE["green"], PALETTE["green_accent"], width=1.8),
        text(118, 479, "✓", size=20, weight=900, fill=PALETTE["green_accent"], anchor="middle"),
        text(154, 463, "不强迫先填表，先帮你把眼前这件真实工作做成。", size=16, weight=700),
        text(154, 492, "适配 Claude Code · Cursor · Codex · Antigravity · Pi · WorkBuddy", size=13, weight=600, fill=PALETTE["muted"]),
        # Right hub & 4 satellites
        path("M 920 140 Q 1060 55 1210 140", color=PALETTE["line"], width=1.8, dash="6 7"),
        path("M 1210 140 Q 1330 300 1210 470", color=PALETTE["line"], width=1.8, dash="6 7"),
        path("M 1210 470 Q 1060 555 920 470", color=PALETTE["line"], width=1.8, dash="6 7"),
        path("M 920 470 Q 800 300 920 140", color=PALETTE["line"], width=1.8, dash="6 7"),
        path("M 1065 305 Q 995 225 920 140", color=PALETTE["purple_accent"], width=3.0),
        path("M 1065 305 Q 1140 225 1210 140", color=PALETTE["blue_accent"], width=3.0),
        path("M 1065 305 Q 1140 385 1210 470", color=PALETTE["green_accent"], width=3.0),
        path("M 1065 305 Q 995 385 920 470", color=PALETTE["amber_accent"], width=3.0),
        # Center hub
        circle(1065, 305, 86, PALETTE["white"], PALETTE["purple_accent"], width=3.0, shadow=True),
        circle(1065, 305, 58, PALETTE["purple"], PALETTE["purple_accent"], width=1.5),
        text(1065, 301, "Told You", size=22, weight=900, anchor="middle"),
        text(1065, 327, "协作教练", size=14, weight=700, fill=PALETTE["muted"], anchor="middle"),
        # Satellite 1: 深度拷问
        circle(920, 140, 62, PALETTE["purple"], PALETTE["purple_accent"], width=2.0, shadow=True),
        circle(920, 121, 11, PALETTE["purple_accent"], PALETTE["purple_accent"]),
        text(920, 155, "深度拷问", size=16, weight=800, anchor="middle"),
        text(920, 175, "每次 1 题", size=12, weight=600, fill=PALETTE["muted"], anchor="middle"),
        # Satellite 2: 随行笔记
        circle(1210, 140, 62, PALETTE["blue"], PALETTE["blue_accent"], width=2.0, shadow=True),
        circle(1210, 121, 11, PALETTE["blue_accent"], PALETTE["blue_accent"]),
        text(1210, 155, "随行笔记", size=16, weight=800, anchor="middle"),
        text(1210, 175, "1 行伴学", size=12, weight=600, fill=PALETTE["muted"], anchor="middle"),
        # Satellite 3: 12 行交接
        circle(1210, 470, 62, PALETTE["green"], PALETTE["green_accent"], width=2.0, shadow=True),
        circle(1210, 451, 11, PALETTE["green_accent"], PALETTE["green_accent"]),
        text(1210, 485, "12 行交接", size=16, weight=800, anchor="middle"),
        text(1210, 505, "换窗不断片", size=12, weight=600, fill=PALETTE["muted"], anchor="middle"),
        # Satellite 4: 规则进化
        circle(920, 470, 62, PALETTE["amber"], PALETTE["amber_accent"], width=2.0, shadow=True),
        circle(920, 451, 11, PALETTE["amber_accent"], PALETTE["amber_accent"]),
        text(920, 485, "规则进化", size=16, weight=800, anchor="middle"),
        text(920, 505, "熟练后毕业", size=12, weight=600, fill=PALETTE["muted"], anchor="middle"),
    ]
    return svg_wrap(w, h, body)


def build_architecture() -> str:
    w, h = 1400, 720
    body = [
        text(60, 60, "Told You 五层正交架构", size=32, weight=900),
        text(60, 92, "Process-First 元教练：1 总控 + 3 专家 + 6 通用元能力模块 + 确定性脚本 + 双层存储", size=16, weight=500, fill=PALETTE["muted"]),
        # Main container
        rect(56, 124, 1288, 548, PALETTE["white"], PALETTE["line"], r=28, shadow=True),
        # Left column: SKILL.md router
        rect(86, 200, 232, 240, PALETTE["blue"], PALETTE["blue_accent"], r=26),
        circle(202, 252, 28, PALETTE["white"], PALETTE["blue_accent"], width=2.0),
        text(202, 259, "↗", size=22, weight=900, fill=PALETTE["blue_accent"], anchor="middle"),
        text(202, 305, "入口与路由门禁", size=18, weight=800, anchor="middle"),
        text(202, 333, "SKILL.md (<105 行)", size=13, weight=700, fill=PALETTE["muted"], anchor="middle", cls="mono"),
        rect(108, 355, 188, 30, PALETTE["white"], PALETTE["line"], r=15),
        text(202, 375, "纯求助模式：不擅自开工", size=12, weight=700, anchor="middle"),
        rect(108, 394, 188, 30, PALETTE["white"], PALETTE["line"], r=15),
        text(202, 414, "先赢第一仗 · 复述门禁", size=12, weight=700, anchor="middle"),
        # Fanning curves from router to 3 experts
        path("M 318 320 C 375 320 380 205 436 205", color=PALETTE["purple_accent"], width=2.8, arrow=True),
        path("M 318 320 C 375 320 380 320 436 320", color=PALETTE["green_accent"], width=2.8, arrow=True),
        path("M 318 320 C 375 320 380 435 436 435", color=PALETTE["amber_accent"], width=2.8, arrow=True),
        # Middle column: 3 experts
        rect(440, 158, 456, 94, PALETTE["purple"], PALETTE["purple_accent"], r=22),
        circle(484, 205, 22, PALETTE["white"], PALETTE["purple_accent"], width=1.8),
        text(484, 211, "A", size=16, weight=900, fill=PALETTE["purple_accent"], anchor="middle"),
        text(520, 198, "开始前 · Diagnoser", size=18, weight=800),
        text(520, 226, "只读扫描工作区 · 选模型与思考档 · 行为锚点轻量建档", size=13, weight=600, fill=PALETTE["muted"]),
        rect(440, 273, 456, 94, PALETTE["green"], PALETTE["green_accent"], r=22),
        circle(484, 320, 22, PALETTE["white"], PALETTE["green_accent"], width=1.8),
        text(484, 326, "B", size=16, weight=900, fill=PALETTE["green_accent"], anchor="middle"),
        text(520, 313, "做事中 · Copilot", size=18, weight=800),
        text(520, 341, "四阶段感知 · 随行 1 行笔记 · 学徒交棒 Your Turn", size=13, weight=600, fill=PALETTE["muted"]),
        rect(440, 388, 456, 94, PALETTE["amber"], PALETTE["amber_accent"], r=22),
        circle(484, 435, 22, PALETTE["white"], PALETTE["amber_accent"], width=1.8),
        text(484, 441, "C", size=16, weight=900, fill=PALETTE["amber_accent"], anchor="middle"),
        text(520, 428, "做完后 · Evolver", size=18, weight=800),
        text(520, 456, "纠偏蒸馏 · 结构防错阶梯 · 规则升级与自动毕业", size=13, weight=600, fill=PALETTE["muted"]),
        # Converging curves to right column
        path("M 896 205 C 948 205 950 265 1002 265", color=PALETTE["purple_accent"], width=2.4, arrow=True),
        path("M 896 320 C 948 320 950 265 1002 265", color=PALETTE["green_accent"], width=2.4, arrow=True),
        path("M 896 435 C 948 435 950 385 1002 385", color=PALETTE["amber_accent"], width=2.4, arrow=True),
        # Right column top: Deterministic scripts
        rect(1006, 158, 308, 178, PALETTE["slate_bg"], PALETTE["slate_bg"], r=22),
        text(1030, 194, "确定性脚本层（纯标准库）", size=15, weight=800, fill="#FFFFFF"),
        text(1030, 224, "scan_workspace.py · 只读体检", size=12, weight=600, fill="#CBD5E1", cls="mono"),
        text(1030, 248, "profile_ops.py · record-reflection", size=12, weight=600, fill="#CBD5E1", cls="mono"),
        text(1030, 272, "lookback_sessions.py · 7 天体检", size=12, weight=600, fill="#CBD5E1", cls="mono"),
        text(1030, 296, "profile_contract.py · Schema v2.0", size=12, weight=600, fill="#CBD5E1", cls="mono"),
        text(1030, 320, "无 Python 时自动降级为纯对话", size=12, weight=700, fill="#93C5FD"),
        # Right column bottom: Cold/Hot context
        rect(1006, 354, 308, 128, PALETTE["coral"], PALETTE["coral_accent"], r=22),
        text(1030, 388, "双层本地存储（零上传）", size=15, weight=800),
        text(1030, 416, "全局画像：~/.told-you/profile.json", size=12, weight=700, fill=PALETTE["muted"]),
        text(1030, 440, "项目书签：active_handoff.md (≤12 行)", size=12, weight=700, fill=PALETTE["muted"]),
        text(1030, 464, "可导出：AGENTS.md / CLAUDE.md", size=12, weight=700, fill=PALETTE["muted"]),
        # Bottom strip: 6 capability packs
        rect(86, 514, 1228, 126, "#F8FAFF", PALETTE["line"], r=22),
        text(112, 548, "六门通用 AI 协作元能力模块（跨行业适用，每次最多挂载 1 份；深水区配合外部垂直 Skill）", size=15, weight=800),
        rect(112, 566, 184, 54, PALETTE["white"], PALETTE["line"], r=14),
        text(204, 590, "问题界定", size=14, weight=800, anchor="middle"),
        text(204, 609, "唯一决策 / 拆切片", size=11, weight=600, fill=PALETTE["muted"], anchor="middle"),
        rect(310, 566, 184, 54, PALETTE["white"], PALETTE["line"], r=14),
        text(402, 590, "承重提示词", size=14, weight=800, anchor="middle"),
        text(402, 609, "四问提深 / 行话命名", size=11, weight=600, fill=PALETTE["muted"], anchor="middle"),
        rect(508, 566, 184, 54, PALETTE["white"], PALETTE["line"], r=14),
        text(600, 590, "上下文交接", size=14, weight=800, anchor="middle"),
        text(600, 609, "12 行书签 / 双层档案", size=11, weight=600, fill=PALETTE["muted"], anchor="middle"),
        rect(706, 566, 184, 54, PALETTE["white"], PALETTE["line"], r=14),
        text(798, 590, "反幻觉验真", size=14, weight=800, anchor="middle"),
        text(798, 609, "三态验真 / 离线基线", size=11, weight=600, fill=PALETTE["muted"], anchor="middle"),
        rect(904, 566, 184, 54, PALETTE["white"], PALETTE["line"], r=14),
        text(996, 590, "模型与快车道", size=14, weight=800, anchor="middle"),
        text(996, 609, "按成本选档 / 低风险直通", size=11, weight=600, fill=PALETTE["muted"], anchor="middle"),
        rect(1102, 566, 184, 54, PALETTE["white"], PALETTE["line"], r=14),
        text(1194, 590, "人机分工", size=14, weight=800, anchor="middle"),
        text(1194, 609, "随行笔记 / 学徒交棒", size=11, weight=600, fill=PALETTE["muted"], anchor="middle"),
    ]
    return svg_wrap(w, h, body)


def build_workflow() -> str:
    w, h = 1440, 490
    steps = [
        ("1", "逐题拷问", "每次只问 1 题", "挑隐性假设与矛盾", PALETTE["blue"], PALETTE["blue_accent"]),
        ("2", "提深命名", "四问变深不变大", "翻译行话与一手来源", PALETTE["purple"], PALETTE["purple_accent"]),
        ("3", "复述门禁", "2-3 句确认底线", "交付物与验真线对齐", PALETTE["green"], PALETTE["green_accent"]),
        ("4", "三态交付", "区分提议/执行/验真", "拿实测输出交卷", PALETTE["coral"], PALETTE["coral_accent"]),
        ("5", "12 行交接", "热书签写入本地", "换窗口只带交接单", PALETTE["amber"], PALETTE["amber_accent"]),
        ("6", "纠偏进化", "提取纠偏进规则", "连续达标自动毕业", PALETTE["blue"], PALETTE["blue_accent"]),
    ]
    body = [
        text(60, 60, "一次完整协作的 6 步闭环", size=30, weight=900),
        text(60, 92, "四阶段感知（探索 · 交付 · 验真 · 沉淀）：从模糊想法到实测交付，再到下次自动变聪明", size=16, weight=500, fill=PALETTE["muted"]),
    ]
    start_x = 60
    card_w = 196
    gap = 28
    for idx, (num, title_txt, line1, line2, fill_c, accent_c) in enumerate(steps):
        x = start_x + idx * (card_w + gap)
        y = 142
        body.append(rect(x, y, card_w, 194, fill_c, accent_c, r=24, shadow=True))
        body.append(circle(x + card_w / 2, y + 40, 20, PALETTE["white"], accent_c, width=1.8))
        body.append(text(x + card_w / 2, y + 46, num, size=18, weight=900, fill=accent_c, anchor="middle"))
        body.append(text(x + card_w / 2, y + 98, title_txt, size=18, weight=800, anchor="middle"))
        body.append(text(x + card_w / 2, y + 134, line1, size=13, weight=700, fill=PALETTE["ink"], anchor="middle"))
        body.append(text(x + card_w / 2, y + 160, line2, size=12, weight=500, fill=PALETTE["muted"], anchor="middle"))
        if idx < len(steps) - 1:
            ax1 = x + card_w + 4
            ax2 = x + card_w + gap - 4
            body.append(line(ax1, y + 97, ax2, y + 97, color="#8EA0C5", width=2.4, arrow=True))
    # Bottom summary pill
    body.append(rect(200, 382, 1040, 66, PALETTE["white"], PALETTE["line"], r=22, shadow=True))
    body.append(
        text(
            720,
            421,
            "随行模式不打断干活（末尾附 1 行 💡 教练笔记）；目标/路线/动作分离，两轮无新进展即止损。",
            size=15,
            weight=700,
            anchor="middle",
        )
    )
    return svg_wrap(w, h, body)


def build_evolution() -> str:
    w, h = 1400, 560
    body = [
        text(60, 60, "纠偏自进化与结构防错阶梯", size=30, weight=900),
        text(60, 92, "能靠目录和脚本根治的坑，绝不堆文字规则祈祷 AI 记住", size=16, weight=500, fill=PALETTE["muted"]),
        # Left panel: 3-tier error prevention ladder
        rect(60, 132, 600, 376, PALETTE["white"], PALETTE["line"], r=26, shadow=True),
        text(92, 174, "纠错优先级阶梯（从上到下）", size=20, weight=800),
        rect(92, 202, 536, 78, PALETTE["green"], PALETTE["green_accent"], r=18),
        text(118, 234, "1. 先改目录或结构（最高优先级）", size=16, weight=800),
        text(118, 260, "如只读原始材料放 01_raw/，让误覆盖根本不会发生", size=13, weight=600, fill=PALETTE["muted"]),
        rect(92, 298, 536, 78, PALETTE["blue"], PALETTE["blue_accent"], r=18),
        text(118, 330, "2. 再上模板与确定性脚本校验", size=16, weight=800),
        text(118, 356, "格式、字段与导出门槛交给 profile_contract.py 兜底", size=13, weight=600, fill=PALETTE["muted"]),
        rect(92, 394, 536, 78, PALETTE["amber"], PALETTE["amber_accent"], r=18),
        text(118, 426, "3. 最后才写半年有效期文字规则", size=16, weight=800),
        text(118, 452, "只保留半年后依然成立、且真正改变下次行为的短句", size=13, weight=600, fill=PALETTE["muted"]),
        # Right panel: Confidence & Graduation loop
        rect(700, 132, 640, 376, PALETTE["white"], PALETTE["line"], r=26, shadow=True),
        text(732, 174, "规则置信度演化与自动毕业瘦身", size=20, weight=800),
        rect(732, 202, 272, 114, PALETTE["purple"], PALETTE["purple_accent"], r=18),
        text(754, 236, "0.3 · 会话提炼 / 7 天回溯", size=16, weight=800),
        text(754, 264, "record-reflection · lookback", size=12, weight=600, fill=PALETTE["muted"]),
        text(754, 288, "仅记录候选，不污染规则", size=13, weight=600, fill=PALETTE["muted"]),
        line(1010, 259, 1030, 259, color=PALETTE["purple_accent"], width=2.4, arrow=True),
        rect(1036, 202, 272, 114, PALETTE["blue"], PALETTE["blue_accent"], r=18),
        text(1058, 236, "0.6 · 重复出现提醒", size=16, weight=800),
        text(1058, 264, "第二次踩坑自动提示", size=13, weight=600, fill=PALETTE["muted"]),
        text(1058, 288, "交给用户决定是否固化", size=13, weight=600, fill=PALETTE["muted"]),
        path("M 1172 316 L 1172 346", color=PALETTE["green_accent"], width=2.4, arrow=True),
        rect(1036, 352, 272, 120, PALETTE["green"], PALETTE["green_accent"], r=18),
        text(1058, 386, "0.9 · 用户确认导出", size=16, weight=800),
        text(1058, 414, "写入 ~/.told-you/profile.json", size=12, weight=600, fill=PALETTE["muted"]),
        text(1058, 440, "同步进 AGENTS.md / CLAUDE.md", size=12, weight=600, fill=PALETTE["muted"]),
        line(1030, 412, 1010, 412, color=PALETTE["coral_accent"], width=2.4, arrow=True),
        rect(732, 352, 272, 120, PALETTE["coral"], PALETTE["coral_accent"], r=18),
        text(754, 386, "graduated · 自动毕业", size=16, weight=800),
        text(754, 414, "连续 3 次复盘稳定 ≥4 分", size=13, weight=600, fill=PALETTE["muted"]),
        text(754, 440, "退出规则导出，永不臃肿", size=13, weight=600, fill=PALETTE["muted"]),
    ]
    return svg_wrap(w, h, body)


def build_boundaries() -> str:
    w, h = 1280, 620
    rows = [
        ("纯求助 / 问怎么用", "SKILL.md 纯求助模式", "只答用法并给一句可复制提问 · 绝不擅自开工或改文件", PALETTE["blue"], PALETTE["blue_accent"]),
        ("开始前 · 杂乱或 7 天体检", "experts/diagnoser.md", "只读扫描、选模型与思考档、授权 7 天回溯 · 不代做重活", PALETTE["purple"], PALETTE["purple_accent"]),
        ("做事中 · 四阶段与快车道", "experts/copilot.md", "探索期轻推、清晰度×风险快车道直通 · 不静默改正式画像", PALETTE["green"], PALETTE["green_accent"]),
        ("随行伴学 / 学徒交棒", "Observe / Your Turn", "不打断只附 1 行 💡 教练笔记；或留关键 1 步由你练手", PALETTE["amber"], PALETTE["amber_accent"]),
        ("做完后 · 复盘与规则毕业", "experts/evolver.md", "会话提炼 + 7 天体检、结构防错、规则毕业 · 不编造事实", PALETTE["coral"], PALETTE["coral_accent"]),
    ]
    body = [
        text(60, 60, "清晰的职责与协作边界", size=30, weight=900),
        text(60, 92, "同一时间只加载一位专家，各司其职不越权", size=16, weight=500, fill=PALETTE["muted"]),
        text(86, 134, "你遇到的场景", size=13, weight=700, fill=PALETTE["muted"]),
        text(370, 134, "唯一主责入口", size=13, weight=700, fill=PALETTE["muted"]),
        text(670, 134, "做什么 · 明确不做什么", size=13, weight=700, fill=PALETTE["muted"]),
    ]
    for idx, (scene, owner, boundary, fill_c, accent_c) in enumerate(rows):
        y = 152 + idx * 84
        body.append(rect(60, y, 1160, 68, PALETTE["white"], PALETTE["line"], r=18, shadow=True))
        body.append(rect(76, y + 14, 248, 40, fill_c, accent_c, r=12, width=1.2))
        body.append(text(200, y + 40, scene, size=14, weight=800, anchor="middle"))
        body.append(text(370, y + 40, owner, size=15, weight=800, fill=PALETTE["purple_accent"], cls="mono"))
        body.append(text(670, y + 40, boundary, size=14, weight=600, fill=PALETTE["muted"]))
    return svg_wrap(w, h, body)


def build_catalog() -> str:
    w, h = 1400, 620
    cards = [
        ("problem-framing", "问题界定与拆解", "解决：改好一点 / 目标打架", "带走：唯一决策 + 最小可验收切片", PALETTE["blue"], PALETTE["blue_accent"]),
        ("prompt-sharpening", "承重词提示词", "解决：词穷 / 废话多返工", "带走：三段式改写 + 1 句点破理由", PALETTE["purple"], PALETTE["purple_accent"]),
        ("context-and-handoff", "上下文与冷热交接", "解决：聊长跑偏 / 换窗失忆", "带走：12 行书签 + 全局双层存储", PALETTE["green"], PALETTE["green_accent"]),
        ("verification-and-truth", "反幻觉与三态验真", "解决：编文献 / 光喊改好了", "带走：三态验真 + 五大门类离线基线", PALETTE["coral"], PALETTE["coral_accent"]),
        ("model-and-budget", "模型档位与快车道", "解决：盲开高思考 / 仪式拖慢", "带走：按错误成本选档 + 低风险直通", PALETTE["amber"], PALETTE["amber_accent"]),
        ("co-working-and-delegation", "人机分工与外接 Skill", "解决：越用越依赖 / 领域太浅", "带走：随行笔记 + 学徒交棒 + 协同外接", PALETTE["blue"], PALETTE["blue_accent"]),
    ]
    body = [
        text(60, 60, "六门通用 AI 协作元能力模块", size=30, weight=900),
        text(60, 92, "跨行业通用的 AI 协作基本功 · 每次按需挂载 1 份，深水区无缝配合外部垂直 Skill", size=16, weight=500, fill=PALETTE["muted"]),
    ]
    card_w, card_h, gap_x, gap_y = 408, 192, 28, 28
    for idx, (slug, title_txt, pain, takeaway, fill_c, accent_c) in enumerate(cards):
        col = idx % 3
        row = idx // 3
        x = 60 + col * (card_w + gap_x)
        y = 132 + row * (card_h + gap_y)
        body.append(rect(x, y, card_w, card_h, PALETTE["white"], PALETTE["line"], r=22, shadow=True))
        body.append(rect(x + 24, y + 20, 248, 30, fill_c, accent_c, r=15, width=1.2))
        body.append(text(x + 148, y + 40, slug, size=12, weight=700, anchor="middle", cls="mono"))
        body.append(text(x + 24, y + 86, title_txt, size=20, weight=800))
        body.append(text(x + 24, y + 120, pain, size=14, weight=500, fill=PALETTE["muted"]))
        body.append(rect(x + 24, y + 140, card_w - 48, 34, "#F8FAFF", PALETTE["line"], r=10, width=1.0))
        body.append(text(x + 36, y + 162, takeaway, size=13, weight=700))
    return svg_wrap(w, h, body)


def build_modes() -> str:
    w, h = 1440, 540
    modes = [
        ("纯求助模式", "问怎么用 / 装好没", "不擅自启动重任务", "简短答用法 + 给 1 句", "可直接复制的提问", PALETTE["blue"], PALETTE["blue_accent"]),
        ("清晰度×风险快车道", "三要素齐备且", "低风险可逆操作", "1 句极简复述直接", "开工，零多余反问", PALETTE["green"], PALETTE["green_accent"]),
        ("逐题剥洋葱拷问", "需求含糊 / 有矛盾", "或涉及高风险改动", "每次只问最致命 1 题", "带代价给出推荐立场", PALETTE["purple"], PALETTE["purple_accent"]),
        ("随行微教练 Observe", "开启随行伴学", "平时正常干活时", "绝不打断干活，末尾", "附 1 行 💡 教练笔记", PALETTE["amber"], PALETTE["amber_accent"]),
        ("学徒交棒 Your Turn", "要求教我练手", "或别全包圆时", "AI 搭 80% 骨架，留", "关键 1 步由你填完点评", PALETTE["coral"], PALETTE["coral_accent"]),
    ]
    body = [
        text(60, 60, "五种协作与教学模式：自动适配新手到老手", size=30, weight=900),
        text(60, 92, "不强迫走同一套流程——按提问阶段、任务清晰度与你的学习意愿动态切换", size=16, weight=500, fill=PALETTE["muted"]),
    ]
    card_w, card_h, gap = 248, 274, 20
    for idx, (m_title, trig1, trig2, act1, act2, fill_c, accent_c) in enumerate(modes):
        x = 60 + idx * (card_w + gap)
        y = 134
        cx = x + card_w / 2
        body.append(rect(x, y, card_w, card_h, PALETTE["white"], PALETTE["line"], r=22, shadow=True))
        body.append(rect(x + 18, y + 18, card_w - 36, 38, fill_c, accent_c, r=14, width=1.4))
        body.append(text(cx, y + 43, m_title, size=15, weight=800, anchor="middle"))
        body.append(text(x + 20, y + 88, "什么时候触发", size=12, weight=700, fill=PALETTE["muted"]))
        body.append(text(x + 20, y + 114, trig1, size=14, weight=700))
        body.append(text(x + 20, y + 136, trig2, size=14, weight=700))
        body.append(line(x + 20, y + 158, x + card_w - 20, y + 158, color=PALETTE["line"], width=1.2, arrow=False))
        body.append(text(x + 20, y + 186, "AI 怎么配合", size=12, weight=700, fill=PALETTE["muted"]))
        body.append(text(x + 20, y + 212, act1, size=14, weight=600))
        body.append(text(x + 20, y + 234, act2, size=14, weight=600))
    body.append(rect(120, 442, 1200, 62, PALETTE["white"], PALETTE["line"], r=22, shadow=True))
    body.append(
        text(
            720,
            479,
            "四阶段感知（探索 · 交付 · 验真 · 沉淀）：探索期轻推不拷问，交付期对齐底线，随时可说“直接干”或“说人话”。",
            size=15,
            weight=700,
            anchor="middle",
        )
    )
    return svg_wrap(w, h, body)


def build_logic_flow() -> str:
    w, h = 1440, 760
    body = [
        text(60, 56, "Told You 完整工作逻辑决策图", size=30, weight=900),
        text(60, 88, "你发来一句话后，内部如何判断阶段、防走偏并完成三态交付", size=16, weight=500, fill=PALETTE["muted"]),
        # Step 1: Entry + Gate 1
        rect(60, 122, 310, 86, PALETTE["white"], PALETTE["line"], r=20, shadow=True),
        text(215, 158, "你发来一句话", size=18, weight=800, anchor="middle"),
        text(215, 184, "自然语言 或 /told-you", size=13, weight=600, fill=PALETTE["muted"], anchor="middle"),
        line(374, 165, 424, 165, color=PALETTE["blue_accent"], width=2.6, arrow=True),
        rect(430, 122, 360, 86, PALETTE["blue"], PALETTE["blue_accent"], r=20, shadow=True),
        text(610, 158, "门禁 1：只是问怎么用？", size=18, weight=800, anchor="middle"),
        text(610, 184, "纯求助绝不擅自启动重任务", size=13, weight=600, fill=PALETTE["muted"], anchor="middle"),
        # Yes branch right
        line(794, 165, 890, 165, color=PALETTE["blue_accent"], width=2.4, arrow=True),
        text(842, 154, "是", size=13, weight=800, fill=PALETTE["blue_accent"], anchor="middle"),
        rect(896, 122, 484, 86, PALETTE["white"], PALETTE["blue_accent"], r=20, shadow=True),
        text(922, 156, "纯求助模式（Help-Only）", size=17, weight=800),
        text(922, 184, "简短答用法 + 给 1 句可复制提问，绝不改任何文件", size=13, weight=600, fill=PALETTE["muted"]),
        # No branch down to Gate 2
        line(610, 212, 610, 250, color=PALETTE["purple_accent"], width=2.6, arrow=True),
        text(632, 236, "否 · 进入真实任务", size=13, weight=800, fill=PALETTE["purple_accent"]),
        rect(60, 256, 1320, 96, PALETTE["white"], PALETTE["purple_accent"], r=22, shadow=True),
        text(88, 294, "门禁 2：先判所处四阶段（不拿交付期严苛标准去挑刺探索期短问句）", size=17, weight=800),
        rect(88, 308, 286, 30, PALETTE["blue"], PALETTE["blue_accent"], r=15, width=1.0),
        text(231, 328, "探索 Explore · 轻推不拷问", size=13, weight=700, anchor="middle"),
        rect(392, 308, 296, 30, PALETTE["purple"], PALETTE["purple_accent"], r=15, width=1.0),
        text(540, 328, "交付 Execute · 按风险对齐", size=13, weight=700, anchor="middle"),
        rect(706, 308, 296, 30, PALETTE["coral"], PALETTE["coral_accent"], r=15, width=1.0),
        text(854, 328, "验真 Verify · 强制三态实测", size=13, weight=700, anchor="middle"),
        rect(1020, 308, 332, 30, PALETTE["amber"], PALETTE["amber_accent"], r=15, width=1.0),
        text(1186, 328, "沉淀 Reuse · 会话提炼或 7 天体检", size=13, weight=700, anchor="middle"),
        # Split to Clarity x Risk Router
        path("M 540 352 C 540 378 390 368 390 396", color=PALETTE["green_accent"], width=2.6, arrow=True),
        path("M 820 352 C 820 378 1040 368 1040 396", color=PALETTE["purple_accent"], width=2.6, arrow=True),
        rect(60, 400, 640, 102, PALETTE["green"], PALETTE["green_accent"], r=20, shadow=True),
        text(88, 436, "⚡ 清晰度 × 风险快车道（三要素齐备 + 低风险可逆）", size=17, weight=800),
        text(88, 464, "目标、底线、验收都已给清，1 句极简复述直接开工，不来回追问", size=14, weight=600, fill=PALETTE["muted"]),
        text(88, 488, "随时可切换：回复“深度拷问我”立即切回右路", size=12, weight=700, fill=PALETTE["green_accent"]),
        rect(740, 400, 640, 102, PALETTE["purple"], PALETTE["purple_accent"], r=20, shadow=True),
        text(768, 436, "🧅 逐题剥洋葱 + 复述门禁（含糊 / 有矛盾 / 高风险）", size=17, weight=800),
        text(768, 464, "每次只问最致命 1 题 → 带代价给推荐 → 2–3 句复述确认后再动", size=14, weight=600, fill=PALETTE["muted"]),
        text(768, 488, "随时可跳过：回复“按推荐的直接开干”立即执行", size=12, weight=700, fill=PALETTE["purple_accent"]),
        # Converge to Execution + Teaching Layer
        line(380, 504, 380, 534, color=PALETTE["green_accent"], width=2.4, arrow=True),
        line(1060, 504, 1060, 534, color=PALETTE["purple_accent"], width=2.4, arrow=True),
        rect(60, 538, 1320, 88, PALETTE["white"], PALETTE["line"], r=20, shadow=True),
        text(88, 572, "执行与伴学层：按需挂载 1 份通用元能力（6 选 1） · 深水区配合外部垂直 Skill", size=16, weight=800),
        rect(88, 584, 386, 30, PALETTE["amber"], PALETTE["amber_accent"], r=15, width=1.0),
        text(281, 604, "💡 随行模式：不打断干活，末尾附 1 行笔记", size=13, weight=700, anchor="middle"),
        rect(492, 584, 396, 30, PALETTE["coral"], PALETTE["coral_accent"], r=15, width=1.0),
        text(690, 604, "✍️ 学徒模式：留关键 1 步由你填完再点评", size=13, weight=700, anchor="middle"),
        rect(906, 584, 446, 30, "#F1F5F9", PALETTE["line"], r=15, width=1.0),
        text(1129, 604, "🛑 防跑偏：目标/路线分离 · 2 轮无进展即止损", size=13, weight=700, anchor="middle"),
        # Bottom Output Layer
        line(380, 628, 380, 654, color="#8EA0C5", width=2.4, arrow=True),
        line(1060, 628, 1060, 654, color="#8EA0C5", width=2.4, arrow=True),
        rect(60, 658, 640, 78, PALETTE["white"], PALETTE["green_accent"], r=18, shadow=True),
        text(88, 690, "✓ 三态验真交付（区分 proposed / executed / verified）", size=16, weight=800),
        text(88, 718, "拿真实文件、命令输出或一手 URL 交卷，缺数据标待补，绝不硬编", size=13, weight=600, fill=PALETTE["muted"]),
        rect(740, 658, 640, 78, PALETTE["slate_bg"], PALETTE["slate_bg"], r=18, shadow=True),
        text(768, 690, "💾 双层本地沉淀（零上传 · 自动脱敏）", size=16, weight=800, fill="#FFFFFF"),
        text(768, 718, "项目：≤12 行 active_handoff.md  |  全局：~/.told-you/profile.json", size=13, weight=600, fill="#CBD5E1", cls="mono"),
    ]
    return svg_wrap(w, h, body)


def build_scene_workplace() -> str:
    w, h = 1440, 660
    body = [
        text(60, 56, "真实场景 1：改一份很水的周报（普通 AI vs Told You）", size=30, weight=900),
        text(60, 88, "同样发一句“帮我把周报改专业点”，为什么一个越改越水，一个两轮就能直接交？", size=16, weight=500, fill=PALETTE["muted"]),
        # Left Column: Ordinary AI
        rect(60, 122, 636, 492, PALETTE["white"], PALETTE["coral_accent"], r=24, shadow=True),
        rect(84, 144, 588, 44, PALETTE["coral"], PALETTE["coral_accent"], r=14, width=1.2),
        text(378, 172, "✗ 直接问普通 AI：猜着写 → 编数字 → 返工 4 轮", size=16, weight=800, fill="#B91C1C", anchor="middle"),
        # User bubble left
        rect(84, 212, 588, 66, "#F8FAFC", PALETTE["line"], r=16),
        text(106, 240, "你：", size=14, weight=800),
        text(138, 240, "帮我把这份周报改得专业一点，突出本周亮点。", size=14, weight=600),
        text(106, 264, "（没说给谁看、没说缺了上周转化率基线）", size=12, weight=500, fill=PALETTE["muted"]),
        # Bad AI bubble
        rect(84, 298, 588, 148, "#FFF5F5", PALETTE["coral_accent"], r=16),
        text(106, 328, "普通 AI 盲写输出：", size=14, weight=800, fill="#B91C1C"),
        text(106, 356, "“本周团队高效推进核心项目，转化率环比大幅提升 18.6%，", size=14, weight=500),
        text(106, 380, " 全面赋能业务闭环增长，接下来将继续深化协同……”", size=14, weight=500),
        rect(106, 400, 440, 30, PALETTE["coral"], PALETTE["coral_accent"], r=15, width=1.0),
        text(326, 420, "⚠ 坑：缺基线直接瞎编 18.6% + 满篇空话套话", size=13, weight=700, fill="#B91C1C", anchor="middle"),
        # Left result
        rect(84, 468, 588, 118, PALETTE["coral"], PALETTE["coral_accent"], r=16),
        text(106, 502, "最终结果：", size=15, weight=800, fill="#991B1B"),
        text(106, 532, "老板看完直接打回：“18.6% 哪来的？这页到底想让我拍什么板？”", size=14, weight=700),
        text(106, 560, "被迫反复重写 4 轮，你也没学会下次该怎么问。", size=13, weight=500, fill=PALETTE["muted"]),
        # Right Column: Told You
        rect(744, 122, 636, 492, PALETTE["white"], PALETTE["green_accent"], r=24, shadow=True),
        rect(768, 144, 588, 44, PALETTE["green"], PALETTE["green_accent"], r=14, width=1.2),
        text(1062, 172, "✓ 用了 Told You：先对齐决策 → 拒编数据 → 教你怎么问", size=16, weight=800, fill="#15803D", anchor="middle"),
        # User bubble right
        rect(768, 212, 588, 56, "#F8FAFC", PALETTE["line"], r=16),
        text(790, 245, "你：按原表重做周报，顺便教我以后怎么问才不水。", size=14, weight=600),
        # Coach Q1
        rect(768, 282, 588, 86, "#F5F3FF", PALETTE["purple_accent"], r=16),
        text(790, 310, "Told You 第 1 题（剥唯一决策）：", size=13, weight=800, fill="#6D28D9"),
        text(790, 334, "老板最需要拍板的决定是“下周加人”吗？建议改成一页决策摘要，", size=13, weight=600),
        text(790, 354, "常规进度折成底部 3 行附表。代价是看着没那么满，但通过率高。", size=12, weight=500, fill=PALETTE["muted"]),
        # Coach Q2
        rect(768, 380, 588, 76, "#FFFBEB", PALETTE["amber_accent"], r=16),
        text(790, 408, "Told You 第 2 题（堵幻觉缺口）：", size=13, weight=800, fill="#B45309"),
        text(790, 434, "原表缺上周转化率基线。直接标“待补基线”，绝不编环比数字，好吗？", size=13, weight=600),
        # Right result
        rect(768, 472, 588, 114, PALETTE["green"], PALETTE["green_accent"], r=16),
        text(790, 504, "最终交付（两轮搞定）：", size=15, weight=800, fill="#166534"),
        text(790, 532, "1. 一页决策版周报（数字已回原表 verified，缺项显式标待补）", size=13, weight=700),
        text(790, 558, "2. 附赠 1 段可复制的「目标/底线/验真」提问模板 + 1 句改写理由", size=13, weight=700),
    ]
    return svg_wrap(w, h, body)


def build_scene_research_study() -> str:
    w, h = 1440, 660
    body = [
        text(60, 56, "真实场景 2 & 3：科研拒编文献 · 啃难题/写脚本学徒交棒", size=30, weight=900),
        text(60, 88, "不止替你把事做对，更在关键一步帮你守住底线、练出判断力", size=16, weight=500, fill=PALETTE["muted"]),
        # Left Panel: Research
        rect(60, 122, 636, 492, PALETTE["white"], PALETTE["blue_accent"], r=24, shadow=True),
        rect(84, 144, 588, 44, PALETTE["blue"], PALETTE["blue_accent"], r=14, width=1.2),
        text(378, 172, "🔬 场景 2 · 科研读论文与写综述（绝不编 DOI）", size=16, weight=800, fill="#1D4ED8", anchor="middle"),
        rect(84, 210, 588, 60, "#F8FAFC", PALETTE["line"], r=16),
        text(106, 245, "你：总结这个领域的最新进展，列 10 篇顶会论文和对比。", size=14, weight=600),
        rect(84, 286, 588, 86, "#FFF5F5", PALETTE["coral_accent"], r=16),
        text(106, 314, "Told You 先叫停错误前提：", size=13, weight=800, fill="#B91C1C"),
        text(106, 340, "不凭模型记忆硬凑 10 篇论文！否则极易编造不存在的作者、", size=13, weight=600),
        text(106, 360, "年份或假 DOI 链接。", size=13, weight=600),
        rect(84, 386, 588, 108, "#EFF6FF", PALETTE["blue_accent"], r=16),
        text(106, 414, "正确协作路径（切换模型档位 + 诚实边界）：", size=13, weight=800, fill="#1D4ED8"),
        text(106, 440, "• 能联网：切深度推理档逐篇核对真实 URL / DOI 再做对比矩阵", size=13, weight=600),
        text(106, 466, "• 离线时：显式标明「离线学科基线」，只给范式、检索词与检查点", size=13, weight=600),
        rect(84, 512, 588, 74, PALETTE["blue"], PALETTE["blue_accent"], r=16),
        text(106, 544, "你带走的能力：", size=14, weight=800, fill="#1E40AF"),
        text(106, 570, "分清什么时候必须切深度模型、什么时候必须回到一手原文。", size=13, weight=600),
        # Right Panel: Your Turn
        rect(744, 122, 636, 492, PALETTE["white"], PALETTE["amber_accent"], r=24, shadow=True),
        rect(768, 144, 588, 44, PALETTE["amber"], PALETTE["amber_accent"], r=14, width=1.2),
        text(1062, 172, "✍️ 场景 3 · 学徒交棒 Your Turn（啃难题/写脚本防依赖）", size=16, weight=800, fill="#B45309", anchor="middle"),
        rect(768, 210, 588, 60, "#F8FAFC", PALETTE["line"], r=16),
        text(790, 245, "你：教我练手写个清理下载目录旧安装包的脚本，别全包圆。", size=14, weight=600),
        rect(768, 286, 588, 114, "#FFFBEB", PALETTE["amber_accent"], r=16),
        text(790, 314, "AI 搭好 80% 骨架，把最关键 1 步留给你：", size=13, weight=800, fill="#B45309"),
        rect(790, 326, 544, 60, PALETTE["white"], PALETTE["amber_accent"], r=12),
        text(808, 352, "[Your Turn] 在真正执行删除前，你打算用哪 1 条硬条件", size=13, weight=700),
        text(808, 374, "防止误删刚下载的工作文件？（写 1 句话就行）", size=13, weight=500, fill=PALETTE["muted"]),
        rect(768, 416, 588, 60, "#F8FAFC", PALETTE["line"], r=16),
        text(790, 451, "你：只删 .exe/.msi 且超过 30 天未改，先打印清单确认再删。", size=14, weight=600),
        rect(768, 492, 588, 94, PALETTE["green"], PALETTE["green_accent"], r=16),
        text(790, 524, "✓ 教练即时点评 + 合并交付：", size=14, weight=800, fill="#166534"),
        text(790, 550, "白名单扩展名 + 时间窗口 + 干跑确认三层保险很扎实，", size=13, weight=600),
        text(790, 572, "已补进脚本并跑通干跑测试（verified）。", size=13, weight=600),
    ]
    return svg_wrap(w, h, body)


def build_scene_longtask_lookback() -> str:
    w, h = 1440, 660
    body = [
        text(60, 56, "真实场景 4 & 5：平时不打断、换窗不断片、每周自动体检进化", size=30, weight=900),
        text(60, 88, "把零碎纠偏变成长期稳定的个人 AI 协作习惯", size=16, weight=500, fill=PALETTE["muted"]),
        # Card 1: Observe 1-line coach note
        rect(60, 124, 420, 490, PALETTE["white"], PALETTE["amber_accent"], r=24, shadow=True),
        rect(84, 148, 372, 42, PALETTE["amber"], PALETTE["amber_accent"], r=14, width=1.2),
        text(270, 175, "💡 随行微教练（Observe）", size=16, weight=800, fill="#B45309", anchor="middle"),
        rect(84, 210, 372, 74, "#F8FAFC", PALETTE["line"], r=14),
        text(102, 238, "你：把 raw/sales.csv 按大区汇总，", size=13, weight=600),
        text(102, 262, "缺的月份直接写待补。", size=13, weight=600),
        rect(84, 298, 372, 114, "#F8FAFC", PALETTE["line"], r=14),
        text(102, 326, "AI 正常完成计算与交付：", size=13, weight=800, fill="#15803D"),
        text(102, 352, "• 华东 / 华南汇总对比表（已核对原表）", size=13, weight=500),
        text(102, 376, "• 11 月数据缺失已标注“待补”", size=13, weight=500),
        text(102, 398, "（中间全程零打断、零说教）", size=12, weight=500, fill=PALETTE["muted"]),
        rect(84, 426, 372, 108, "#FFFBEB", PALETTE["amber_accent"], r=14),
        text(102, 454, "💡 教练笔记（仅末尾附 1 行）：", size=13, weight=800, fill="#B45309"),
        text(102, 480, "你给了原文件路径和防编底线，省掉 2 轮返工；", size=12, weight=600),
        text(102, 504, "下次再补一句“结论不超过 10 行”会更稳。", size=12, weight=600),
        text(270, 582, "不打断干活 · 每次只练 1 个习惯", size=13, weight=700, fill=PALETTE["muted"], anchor="middle"),
        # Card 2: 12-line handoff
        rect(510, 124, 420, 490, PALETTE["white"], PALETTE["green_accent"], r=24, shadow=True),
        rect(534, 148, 372, 42, PALETTE["green"], PALETTE["green_accent"], r=14, width=1.2),
        text(720, 175, "🗂️ 12 行热书签换窗续接", size=16, weight=800, fill="#15803D", anchor="middle"),
        rect(534, 210, 372, 266, PALETTE["slate_bg"], PALETTE["slate_bg"], r=16),
        circle(556, 232, 5, "#FF5F56", "#FF5F56"),
        circle(574, 232, 5, "#FFBD2E", "#FFBD2E"),
        circle(592, 232, 5, "#27C93F", "#27C93F"),
        text(612, 237, "active_handoff.md (<=12 行)", size=12, weight=700, fill="#94A3B8", cls="mono"),
        text(554, 274, "目标：Q4 增员周报（不编环比）", size=13, weight=600, fill="#E2E8F0"),
        text(554, 306, "状态：executed（待补转化率基线）", size=13, weight=600, fill="#93C5FD"),
        text(554, 338, "证据：04_outputs/weekly_v02.md", size=13, weight=600, fill="#86EFAC"),
        text(554, 370, "禁止：不得覆盖 01_raw/ 原表", size=13, weight=600, fill="#FCA5A5"),
        text(554, 402, "下一步：补基线后做最终验真", size=13, weight=600, fill="#FDE68A"),
        text(554, 434, "冷档案：~/.told-you/profile.json", size=12, weight=600, fill="#CBD5E1", cls="mono"),
        rect(534, 492, 372, 56, PALETTE["green"], PALETTE["green_accent"], r=14),
        text(720, 526, "新窗口说“读 active_handoff.md 接着做”", size=13, weight=700, fill="#166534", anchor="middle"),
        text(720, 582, "不把昨天跑偏的废话带进新窗口", size=13, weight=700, fill=PALETTE["muted"], anchor="middle"),
        # Card 3: 7-day Lookback
        rect(960, 124, 420, 490, PALETTE["white"], PALETTE["purple_accent"], r=24, shadow=True),
        rect(984, 148, 372, 42, PALETTE["purple"], PALETTE["purple_accent"], r=14, width=1.2),
        text(1170, 175, "📊 授权 7 天协作体检单", size=16, weight=800, fill="#6D28D9", anchor="middle"),
        rect(984, 210, 372, 74, "#F5F3FF", PALETTE["purple_accent"], r=14),
        text(1004, 240, "扫描 14 份会话 · 68 条提问", size=14, weight=800),
        text(1004, 266, "纠偏/返工信号 11 次（纠偏率 16.2%）", size=13, weight=600, fill=PALETTE["muted"]),
        rect(984, 298, 372, 74, "#F8FAFC", PALETTE["line"], r=14),
        text(1004, 326, "四阶段分布：", size=12, weight=700, fill=PALETTE["muted"]),
        text(1004, 352, "探索 19  ·  交付 36  ·  验真 9  ·  沉淀 4", size=13, weight=700),
        rect(984, 386, 372, 92, "#FFF5F5", PALETTE["coral_accent"], r=14),
        text(1004, 414, "下周最值得先改的 1 个习惯：", size=13, weight=800, fill="#B91C1C"),
        text(1004, 440, "发任务前先写清「给谁看 + 禁编项 + 验收线」", size=13, weight=600),
        text(1004, 464, "（命中最多的卡点：prompt_clarity）", size=12, weight=500, fill=PALETTE["muted"]),
        rect(984, 492, 372, 56, PALETTE["blue"], PALETTE["blue_accent"], r=14),
        text(1170, 526, "确认后写入 ~/.told-you/profile.json", size=13, weight=700, fill="#1E40AF", anchor="middle"),
        text(1170, 582, "本机只读自动脱敏 · 零数据上传", size=13, weight=700, fill=PALETTE["muted"], anchor="middle"),
    ]
    return svg_wrap(w, h, body)


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    outputs = {
        ASSETS / "told-you-hero.svg": build_hero(),
        ASSETS / "told-you-architecture.svg": build_architecture(),
        ASSETS / "told-you-workflow.svg": build_workflow(),
        ASSETS / "told-you-evolution.svg": build_evolution(),
        ASSETS / "told-you-boundaries.svg": build_boundaries(),
        ASSETS / "told-you-catalog.svg": build_catalog(),
        ASSETS / "told-you-modes.svg": build_modes(),
        ASSETS / "told-you-logic-flow.svg": build_logic_flow(),
        ASSETS / "told-you-scene-workplace.svg": build_scene_workplace(),
        ASSETS / "told-you-scene-research-study.svg": build_scene_research_study(),
        ASSETS / "told-you-scene-longtask-lookback.svg": build_scene_longtask_lookback(),
    }
    for path_out, content in outputs.items():
        path_out.write_text(content, encoding="utf-8")
        print(f"OK: {path_out.relative_to(ROOT)} ({len(content.encode('utf-8'))} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
