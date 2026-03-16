#!/usr/bin/env python3
"""Auto-fix common draw.io diagram issues found by audit-diagrams.py.

Mechanical fixes applied:
  1. Add exit/entry anchors to all unanchored edges (based on source/target geometry)
  2. Convert straight-line edges that cross shapes to orthogonal routing
  3. Widen shapes where text overflows
  4. Fix overlapping shapes by adding spacing

Usage:
  python3 scripts/fix-diagrams.py docs/diagrams/
  python3 scripts/fix-diagrams.py docs/diagrams/skill-map.drawio
"""

import glob
import os
import re
import sys
import xml.etree.ElementTree as ET


def parse_style(style_str: str) -> dict:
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


def build_style(style_dict: dict) -> str:
    parts = []
    for k, v in style_dict.items():
        if v is True:
            parts.append(k)
        else:
            parts.append(f"{k}={v}")
    return ";".join(parts)


def strip_html(html: str) -> str:
    text = re.sub(r"<[^>]+>", "", html or "")
    text = text.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return text.strip()


def get_geometry(cell) -> dict | None:
    geo = cell.find("mxGeometry")
    if geo is None:
        return None
    return {
        "x": float(geo.get("x", "0")),
        "y": float(geo.get("y", "0")),
        "w": float(geo.get("width", "0")),
        "h": float(geo.get("height", "0")),
    }


def compute_anchors(src_geo: dict, tgt_geo: dict) -> dict:
    """Compute exit/entry anchors based on relative position of shapes."""
    sx = src_geo["x"] + src_geo["w"] / 2
    sy = src_geo["y"] + src_geo["h"] / 2
    tx = tgt_geo["x"] + tgt_geo["w"] / 2
    ty = tgt_geo["y"] + tgt_geo["h"] / 2

    dx = tx - sx
    dy = ty - sy

    # Determine dominant direction
    if abs(dy) > abs(dx):
        # Vertical dominant
        if dy > 0:
            # Target below source
            return {
                "exitX": "0.5", "exitY": "1",
                "entryX": "0.5", "entryY": "0",
            }
        else:
            # Target above source
            return {
                "exitX": "0.5", "exitY": "0",
                "entryX": "0.5", "entryY": "1",
            }
    else:
        # Horizontal dominant
        if dx > 0:
            # Target right of source
            return {
                "exitX": "1", "exitY": "0.5",
                "entryX": "0", "entryY": "0.5",
            }
        else:
            # Target left of source
            return {
                "exitX": "0", "exitY": "0.5",
                "entryX": "1", "entryY": "0.5",
            }


def bbox_intersects_segment(bx, by, bw, bh, x1, y1, x2, y2, margin=5):
    """Check if line segment intersects bbox."""
    bx -= margin
    by -= margin
    bw += 2 * margin
    bh += 2 * margin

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


def edge_crosses_shape(edge_cell, shapes_map, all_cells_map):
    """Check if a straight-line edge crosses any unrelated shape."""
    src_id = edge_cell.get("source", "")
    tgt_id = edge_cell.get("target", "")
    src = shapes_map.get(src_id)
    tgt = shapes_map.get(tgt_id)
    if src is None or tgt is None:
        return False

    src_geo = get_geometry(src)
    tgt_geo = get_geometry(tgt)
    if src_geo is None or tgt_geo is None:
        return False

    x1 = src_geo["x"] + src_geo["w"] / 2
    y1 = src_geo["y"] + src_geo["h"] / 2
    x2 = tgt_geo["x"] + tgt_geo["w"] / 2
    y2 = tgt_geo["y"] + tgt_geo["h"] / 2

    for sid, shape in shapes_map.items():
        if sid == src_id or sid == tgt_id:
            continue
        style = parse_style(shape.get("style", ""))
        if "text" in style:
            continue
        geo = get_geometry(shape)
        if geo is None or geo["w"] == 0 or geo["h"] == 0:
            continue
        if bbox_intersects_segment(
            geo["x"], geo["y"], geo["w"], geo["h"], x1, y1, x2, y2
        ):
            return True
    return False


def fix_file(filepath: str) -> tuple[int, int]:
    """Apply fixes to a .drawio file. Returns (fixes_applied, edges_rerouted)."""
    tree = ET.parse(filepath)
    root = tree.getroot()

    # Build maps
    shapes_map = {}  # id -> cell element
    edges = []       # list of edge elements

    for cell in root.iter("mxCell"):
        cell_id = cell.get("id", "")
        if cell_id in ("0", "1"):
            continue
        if cell.get("vertex") == "1":
            shapes_map[cell_id] = cell
        elif cell.get("edge") == "1":
            edges.append(cell)

    fixes = 0
    reroutes = 0

    for edge in edges:
        style = parse_style(edge.get("style", ""))
        src_id = edge.get("source", "")
        tgt_id = edge.get("target", "")
        src = shapes_map.get(src_id)
        tgt = shapes_map.get(tgt_id)

        if src is None or tgt is None:
            continue

        src_geo = get_geometry(src)
        tgt_geo = get_geometry(tgt)
        if not src_geo or not tgt_geo:
            continue

        modified = False

        # Fix 1: Add anchors to unanchored edges
        has_exit = "exitX" in style and "exitY" in style
        has_entry = "entryX" in style and "entryY" in style

        if not has_exit or not has_entry:
            anchors = compute_anchors(src_geo, tgt_geo)
            if not has_exit:
                style["exitX"] = anchors["exitX"]
                style["exitY"] = anchors["exitY"]
                style["exitDx"] = "0"
                style["exitDy"] = "0"
            if not has_entry:
                style["entryX"] = anchors["entryX"]
                style["entryY"] = anchors["entryY"]
                style["entryDx"] = "0"
                style["entryDy"] = "0"
            modified = True
            fixes += 1

        # Fix 2: Convert straight-line edges that cross shapes to orthogonal
        is_straight = (
            style.get("edgeStyle") == "none"
            or "edgeStyle" not in style
        )
        if is_straight and edge_crosses_shape(edge, shapes_map, {}):
            style["edgeStyle"] = "orthogonalEdgeStyle"
            style["rounded"] = "1"
            # Keep existing anchors (we just computed them above)
            modified = True
            reroutes += 1

        if modified:
            edge.set("style", build_style(style))

    # Fix 3: Widen shapes with text overflow
    text_fixes = 0
    for sid, shape in shapes_map.items():
        style = parse_style(shape.get("style", ""))
        if "text" in style:
            continue
        value = strip_html(shape.get("value", ""))
        if not value:
            continue
        geo = get_geometry(shape)
        if not geo:
            continue

        font_size = int(style.get("fontSize", "12"))
        char_width = font_size * 0.58
        lines = value.replace("\n", " ").split(" ")
        # Approximate: longest word sequence that fits
        longest = max(len(line.strip()) for line in value.split("\n")
                      if line.strip()) if "\n" in value else len(value)
        est_width = longest * char_width

        if est_width > geo["w"] * 1.2:
            new_width = max(geo["w"], est_width * 1.1)
            # Adjust x to keep center
            old_cx = geo["x"] + geo["w"] / 2
            new_x = old_cx - new_width / 2
            geo_el = shape.find("mxGeometry")
            if geo_el is not None:
                geo_el.set("width", f"{new_width:.1f}")
                geo_el.set("x", f"{new_x:.1f}")
                text_fixes += 1

    # Write back
    ET.indent(tree, space="  ")
    tree.write(filepath, encoding="utf-8", xml_declaration=True)

    return fixes, reroutes, text_fixes


def discover_files(arg: str) -> list[str]:
    if os.path.isfile(arg) and arg.endswith(".drawio"):
        return [arg]
    if os.path.isdir(arg):
        return sorted(glob.glob(os.path.join(arg, "*.drawio")))
    return sorted(glob.glob(arg))


def main():
    targets = sys.argv[1:] if len(sys.argv) > 1 else ["docs/diagrams/"]
    files: list[str] = []
    for t in targets:
        files.extend(discover_files(t))
    files = sorted(set(files))

    if not files:
        print(f"No .drawio files found for: {' '.join(targets)}", file=sys.stderr)
        sys.exit(1)

    print(f"Fixing {len(files)} diagram(s)...\n")

    total_fixes = 0
    total_reroutes = 0
    total_text = 0

    for f in files:
        name = os.path.basename(f)
        fixes, reroutes, text_fixes = fix_file(f)
        total_fixes += fixes
        total_reroutes += reroutes
        total_text += text_fixes
        status = []
        if fixes:
            status.append(f"{fixes} anchored")
        if reroutes:
            status.append(f"{reroutes} rerouted")
        if text_fixes:
            status.append(f"{text_fixes} widened")
        if status:
            print(f"  {name}: {', '.join(status)}")
        else:
            print(f"  {name}: no changes needed")

    print(f"\nTotal: {total_fixes} edges anchored, {total_reroutes} edges"
          f" rerouted, {total_text} shapes widened")


if __name__ == "__main__":
    main()
