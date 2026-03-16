#!/usr/bin/env python3
"""Audit draw.io diagrams for edge routing and layout issues.

Checks:
  1. Unanchored edges — missing exitX/exitY or entryX/entryY
  2. Edge-through-shape — straight-line path crosses unrelated shape bbox
  3. Overlapping shapes — intersecting bounding boxes (excl. containers/text)
  4. Bidirectional edge overlap — same pair both directions, both unanchored
  5. Self-loops without curve — source == target, no curved in style
  6. Text overflow — estimated text width > shape width

Usage:
  python3 scripts/audit-diagrams.py [path-or-glob]
  python3 scripts/audit-diagrams.py docs/diagrams/
  python3 scripts/audit-diagrams.py docs/diagrams/skill-map.drawio
"""

import glob
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field


# ── Data structures ──────────────────────────────────────────────

@dataclass
class BBox:
    x: float
    y: float
    w: float
    h: float

    @property
    def right(self) -> float:
        return self.x + self.w

    @property
    def bottom(self) -> float:
        return self.y + self.h

    @property
    def cx(self) -> float:
        return self.x + self.w / 2

    @property
    def cy(self) -> float:
        return self.y + self.h / 2


@dataclass
class Shape:
    id: str
    value: str
    style: dict
    bbox: BBox
    is_text: bool = False
    is_container: bool = False


@dataclass
class Edge:
    id: str
    source: str
    target: str
    style: dict
    label: str = ""


@dataclass
class Issue:
    type: str
    severity: str  # "error" | "warn"
    ids: list = field(default_factory=list)
    detail: str = ""


# ── Parsing helpers ──────────────────────────────────────────────

def parse_style(style_str: str) -> dict:
    """Parse mxGraph style string into dict."""
    if not style_str:
        return {}
    result = {}
    for part in style_str.split(";"):
        part = part.strip()
        if not part:
            continue
        if "=" in part:
            k, v = part.split("=", 1)
            result[k] = v
        else:
            result[part] = True
    return result


def strip_html(html: str) -> str:
    """Strip HTML tags and decode entities."""
    text = re.sub(r"<[^>]+>", "", html or "")
    text = text.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    text = text.replace("&quot;", '"').replace("&#39;", "'")
    return text.strip()


def parse_drawio(filepath: str) -> tuple[list[Shape], list[Edge]]:
    """Parse a .drawio file, return shapes and edges."""
    tree = ET.parse(filepath)
    root = tree.getroot()

    shapes = []
    edges = []

    for cell in root.iter("mxCell"):
        cell_id = cell.get("id", "")
        style = parse_style(cell.get("style", ""))
        value = cell.get("value", "")

        # Skip root cells
        if cell_id in ("0", "1"):
            continue

        geo = cell.find("mxGeometry")

        if cell.get("edge") == "1":
            edges.append(Edge(
                id=cell_id,
                source=cell.get("source", ""),
                target=cell.get("target", ""),
                style=style,
                label=strip_html(value),
            ))
        elif cell.get("vertex") == "1" and geo is not None:
            x = float(geo.get("x", "0"))
            y = float(geo.get("y", "0"))
            w = float(geo.get("width", "0"))
            h = float(geo.get("height", "0"))

            is_text = "text" in style
            is_container = cell.get("parent", "") not in ("0", "1", "")

            shapes.append(Shape(
                id=cell_id,
                value=strip_html(value),
                style=style,
                bbox=BBox(x, y, w, h),
                is_text=is_text,
                is_container=is_container,
            ))

    return shapes, edges


# ── Geometry helpers ─────────────────────────────────────────────

def bbox_intersects_segment(bbox: BBox, x1: float, y1: float,
                            x2: float, y2: float, margin: float = 5) -> bool:
    """Check if a line segment intersects with a bounding box (with margin)."""
    bx = bbox.x - margin
    by = bbox.y - margin
    bw = bbox.w + 2 * margin
    bh = bbox.h + 2 * margin

    # Liang-Barsky clipping
    dx = x2 - x1
    dy = y2 - y1
    p = [-dx, dx, -dy, dy]
    q = [x1 - bx, bx + bw - x1, y1 - by, by + bh - y1]

    t0 = 0.0
    t1 = 1.0

    for i in range(4):
        if abs(p[i]) < 1e-10:
            if q[i] < 0:
                return False
        else:
            t = q[i] / p[i]
            if p[i] < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 > t1:
                return False

    return True


def bbox_overlap(a: BBox, b: BBox) -> float:
    """Compute overlap area between two bounding boxes."""
    ox = max(0, min(a.right, b.right) - max(a.x, b.x))
    oy = max(0, min(a.bottom, b.bottom) - max(a.y, b.y))
    return ox * oy


# ── Checks ───────────────────────────────────────────────────────

def check_unanchored_edges(edges: list[Edge]) -> list[Issue]:
    """Edges missing exitX/exitY or entryX/entryY."""
    issues = []
    for e in edges:
        s = e.style
        has_exit = "exitX" in s and "exitY" in s
        has_entry = "entryX" in s and "entryY" in s
        if not has_exit or not has_entry:
            missing = []
            if not has_exit:
                missing.append("exit")
            if not has_entry:
                missing.append("entry")
            issues.append(Issue(
                type="unanchored_edge",
                severity="warn",
                ids=[e.id],
                detail=f"missing {'+'.join(missing)} anchors"
                       f" (src={e.source[:20]}, tgt={e.target[:20]})",
            ))
    return issues


def check_edge_through_shape(
    edges: list[Edge], shapes: list[Shape]
) -> list[Issue]:
    """Straight-line edges (edgeStyle=none) that cross through unrelated shapes."""
    issues = []
    shape_map = {s.id: s for s in shapes if not s.is_text}

    for e in edges:
        # Only check straight-line edges (no routing algorithm)
        if e.style.get("edgeStyle") != "none" and "edgeStyle" not in e.style:
            # edgeStyle=none or no edgeStyle at all = straight line
            pass
        elif e.style.get("edgeStyle") == "none":
            pass
        else:
            continue

        src = shape_map.get(e.source)
        tgt = shape_map.get(e.target)
        if not src or not tgt:
            continue

        # Use anchor points when specified, otherwise center
        exit_x = float(e.style.get("exitX", "0.5"))
        exit_y = float(e.style.get("exitY", "0.5"))
        entry_x = float(e.style.get("entryX", "0.5"))
        entry_y = float(e.style.get("entryY", "0.5"))

        x1 = src.bbox.x + exit_x * src.bbox.w
        y1 = src.bbox.y + exit_y * src.bbox.h
        x2 = tgt.bbox.x + entry_x * tgt.bbox.w
        y2 = tgt.bbox.y + entry_y * tgt.bbox.h

        for s in shapes:
            if s.is_text or s.id == e.source or s.id == e.target:
                continue
            if bbox_intersects_segment(s.bbox, x1, y1, x2, y2):
                issues.append(Issue(
                    type="edge_through_shape",
                    severity="error",
                    ids=[e.id, s.id],
                    detail=f"edge {e.id[:20]} crosses shape "
                           f"'{s.value[:30]}' ({s.id[:20]})",
                ))
    return issues


def check_overlapping_shapes(shapes: list[Shape]) -> list[Issue]:
    """Shape pairs with overlapping bounding boxes (excl. text, containers)."""
    issues = []
    real = [s for s in shapes if not s.is_text]

    for i, a in enumerate(real):
        for b in real[i + 1:]:
            overlap = bbox_overlap(a.bbox, b.bbox)
            if overlap <= 0:
                continue

            # Skip if one contains the other (container pattern)
            a_in_b = (a.bbox.x >= b.bbox.x and a.bbox.y >= b.bbox.y
                      and a.bbox.right <= b.bbox.right
                      and a.bbox.bottom <= b.bbox.bottom)
            b_in_a = (b.bbox.x >= a.bbox.x and b.bbox.y >= a.bbox.y
                      and b.bbox.right <= a.bbox.right
                      and b.bbox.bottom <= a.bbox.bottom)
            if a_in_b or b_in_a:
                continue

            # Skip container heuristic: if one shape is >4x area of other
            # and overlap is >50% of smaller shape, treat as containment
            a_area = a.bbox.w * a.bbox.h
            b_area = b.bbox.w * b.bbox.h
            smaller_area = min(a_area, b_area)
            if smaller_area > 0:
                larger_area = max(a_area, b_area)
                if larger_area > 4 * smaller_area and overlap > 0.5 * smaller_area:
                    continue

            if overlap > 0:
                issues.append(Issue(
                    type="shape_overlap",
                    severity="error",
                    ids=[a.id, b.id],
                    detail=f"'{a.value[:25]}' overlaps '{b.value[:25]}'"
                           f" by {overlap:.0f}px²",
                ))
    return issues


def check_bidirectional_overlap(edges: list[Edge]) -> list[Issue]:
    """Same source↔target pair in both directions, both unanchored."""
    issues = []
    pairs: dict[tuple, list[Edge]] = {}
    for e in edges:
        key = tuple(sorted([e.source, e.target]))
        pairs.setdefault(key, []).append(e)

    for key, group in pairs.items():
        if len(group) < 2:
            continue
        # Check if both directions exist
        dirs = {(e.source, e.target) for e in group}
        if len(dirs) < 2:
            continue
        # Check if any are unanchored
        unanchored = [e for e in group
                      if "exitX" not in e.style or "exitY" not in e.style]
        if len(unanchored) >= 2:
            issues.append(Issue(
                type="bidirectional_overlap",
                severity="error",
                ids=[e.id for e in unanchored],
                detail=f"{len(unanchored)} unanchored edges between same pair",
            ))
    return issues


def check_self_loops(edges: list[Edge]) -> list[Issue]:
    """Self-loops (source == target) without curved style."""
    issues = []
    for e in edges:
        if e.source and e.source == e.target:
            if "curved" not in e.style:
                issues.append(Issue(
                    type="self_loop_no_curve",
                    severity="error",
                    ids=[e.id],
                    detail=f"self-loop on {e.source[:20]} without curved style",
                ))
    return issues


def check_text_overflow(shapes: list[Shape]) -> list[Issue]:
    """Shapes where estimated text width exceeds shape width."""
    issues = []
    for s in shapes:
        if s.is_text or not s.value:
            continue
        # Estimate: ~7px per char at default font size
        font_size = int(s.style.get("fontSize", "12"))
        char_width = font_size * 0.58
        # Use longest line
        lines = s.value.replace("\n", "<br>").split("<br>")
        if not lines:
            continue
        longest = max(len(line.strip()) for line in lines)
        est_width = longest * char_width
        if est_width > s.bbox.w * 1.2:  # 20% tolerance
            issues.append(Issue(
                type="text_overflow",
                severity="warn",
                ids=[s.id],
                detail=f"'{s.value[:30]}' est. {est_width:.0f}px"
                       f" > shape {s.bbox.w:.0f}px",
            ))
    return issues


# ── Main audit ───────────────────────────────────────────────────

def audit_file(filepath: str) -> dict:
    """Run all checks on a single .drawio file."""
    shapes, edges = parse_drawio(filepath)
    name = os.path.basename(filepath)

    all_issues: list[Issue] = []
    all_issues.extend(check_unanchored_edges(edges))
    all_issues.extend(check_edge_through_shape(edges, shapes))
    all_issues.extend(check_overlapping_shapes(shapes))
    all_issues.extend(check_bidirectional_overlap(edges))
    all_issues.extend(check_self_loops(edges))
    all_issues.extend(check_text_overflow(shapes))

    errors = sum(1 for i in all_issues if i.severity == "error")
    warns = sum(1 for i in all_issues if i.severity == "warn")

    if errors > 5:
        severity = "Critical"
    elif errors > 0 or warns > 5:
        severity = "Moderate"
    else:
        severity = "Clean"

    return {
        "file": name,
        "path": filepath,
        "shapes": len(shapes),
        "edges": len(edges),
        "severity": severity,
        "errors": errors,
        "warnings": warns,
        "issues": [
            {
                "type": i.type,
                "severity": i.severity,
                "ids": i.ids,
                "detail": i.detail,
            }
            for i in all_issues
        ],
    }


def discover_files(arg: str) -> list[str]:
    """Resolve argument to list of .drawio file paths."""
    if os.path.isfile(arg) and arg.endswith(".drawio"):
        return [arg]
    if os.path.isdir(arg):
        return sorted(glob.glob(os.path.join(arg, "*.drawio")))
    return sorted(glob.glob(arg))


def print_table(results: list[dict]) -> None:
    """Print summary table to stderr."""
    # Sort: Critical first, then Moderate, then Clean
    order = {"Critical": 0, "Moderate": 1, "Clean": 2}
    results.sort(key=lambda r: (order.get(r["severity"], 9), -r["errors"]))

    print("\n┌─ Diagram Audit Results ────────────────────────────────────┐",
          file=sys.stderr)
    print(f"│ {'Diagram':<30} {'Sev':<10} {'Shapes':>6} {'Edges':>6}"
          f" {'Errors':>6} {'Warns':>6} │", file=sys.stderr)
    print("├────────────────────────────────────────────────────────────┤",
          file=sys.stderr)

    for r in results:
        name = r["file"].replace(".drawio", "")[:28]
        sev = r["severity"]
        marker = "🔴" if sev == "Critical" else "🟡" if sev == "Moderate" else "🟢"
        print(f"│ {marker} {name:<28} {sev:<10} {r['shapes']:>5}"
              f" {r['edges']:>6} {r['errors']:>6} {r['warnings']:>6} │",
              file=sys.stderr)

    print("└────────────────────────────────────────────────────────────┘",
          file=sys.stderr)

    total_e = sum(r["errors"] for r in results)
    total_w = sum(r["warnings"] for r in results)
    crit = sum(1 for r in results if r["severity"] == "Critical")
    mod = sum(1 for r in results if r["severity"] == "Moderate")
    clean = sum(1 for r in results if r["severity"] == "Clean")
    print(f"\nTotal: {len(results)} diagrams — {crit} critical,"
          f" {mod} moderate, {clean} clean", file=sys.stderr)
    print(f"       {total_e} errors, {total_w} warnings\n", file=sys.stderr)


def main():
    targets = sys.argv[1:] if len(sys.argv) > 1 else ["docs/diagrams/"]
    files: list[str] = []
    for t in targets:
        files.extend(discover_files(t))
    files = sorted(set(files))

    if not files:
        print(f"No .drawio files found for: {' '.join(targets)}", file=sys.stderr)
        sys.exit(1)

    print(f"Auditing {len(files)} diagram(s)...\n", file=sys.stderr)

    results = [audit_file(f) for f in files]
    print_table(results)

    # JSON to stdout for programmatic consumption
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
