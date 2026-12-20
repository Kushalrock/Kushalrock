"""Build the four illustrated project index cards from their public descriptions."""

from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
PROJECTS = (
    ("tabula", "Tabula", "Dart", "Self-hosted personal ledger", "Balances, obligations and transfers", "#a96b58", (
        "..........", "..BBBBBB..", "..BPPPPB..", "..BPDDPB..", "..BPPPPB..", "..BPDDPB..", "..BPPPPB..", "..BBBBBB..", "...BBBB...", "..........",
    )),
    ("hours", "Hours", "TypeScript", "A planner for time and tasks", "Calendar, tasks and habits", "#bb995c", (
        "..........", "...BBBB...", "..BPPPPB..", ".BPPKPPPB.", ".BPPKPPPB.", ".BPPKKPPB.", ".BPPPPPPB.", "..BPPPPB..", "...BBBB...", "..........",
    )),
    ("againpage", "Againpage", "TypeScript", "Your own notes, reconnected", "Markdown vault to personal editions", "#779d96", (
        "..........", ".BBBBBBBB.", ".BPPPPPPB.", ".BDDDDDPB.", ".BKKPPPPB.", ".BKKPDDPB.", ".BPPDDDPB.", ".BPPPPPPB.", ".BBBBBBBB.", "..........",
    )),
    ("revisit", "Revisit", "TypeScript", "Offline-first revision", "Study packs for web and Android", "#8e9971", (
        "..........", "....BBBBB.", "....BPPPB.", "..BBBBBPB.", "..BPPPPBB.", ".BBBBBPB..", ".BPPDPBB..", ".BPDPPB...", ".BBBBBB...", "..........",
    )),
)


def build_card(slug, title, language, line1, line2, accent, pixels):
    palette = {"B": accent, "P": "#e3d3b7", "D": "#6b5e50", "K": "#26343a"}
    labels = [
        (106, 37, title, 22, "#f3e2c4", "bold"),
        (106, 64, line1, 14, "#e5ddcc", "normal"),
        (106, 84, line2, 12, "#b6bea9", "normal"),
        (122, 112, language, 13, "#d9c6a4", "normal"),
    ]
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="390" height="134" viewBox="0 0 390 134" role="img" aria-labelledby="title desc" font-family="ui-monospace, SFMono-Regular, Consolas, monospace">',
           f'<title id="title">{title}</title><desc id="desc">{escape(line1)}. {escape(line2)}. Primary language: {language}.</desc>',
           '<rect x="0" y="0" width="390" height="134" rx="5" fill="#151d24"/>',
           '<rect x="5" y="5" width="380" height="124" rx="3" fill="none" stroke="#78654c"/>',
           '<rect x="17" y="18" width="76" height="98" rx="3" fill="#202a2e"/>',
           f'<rect x="106" y="101" width="9" height="10" fill="{accent}"/>']
    for row, values in enumerate(pixels):
        for column, value in enumerate(values):
            if value in palette:
                svg.append(f'<rect x="{25 + column * 6}" y="{36 + row * 6}" width="6" height="6" fill="{palette[value]}" shape-rendering="crispEdges"/>')
    for x, y, content, size, color, weight in labels:
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}">{escape(content)}</text>')
    svg.append('</svg>')
    (ROOT / "assets" / f"project-{slug}.svg").write_text("\n".join(svg) + "\n", encoding="utf-8")


if __name__ == "__main__":
    for project in PROJECTS:
        build_card(*project)
