#!/usr/bin/env python3
"""Second-pass fix: resolve shape overlaps and remaining edge crossings.

Run AFTER fix-diagrams.py. Handles:
  1. Overlapping shapes — push apart with minimum 20px gap
  2. Remaining straight-line edges through shapes — convert to orthogonal

Usage:
  python3 scripts/fix-overlaps.py docs/diagrams/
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
    return text.replace("&amp;", "&").strip()


def get_geo(cell):
    geo = cell.find("mxGeometry")
    if geo is None:
        return None
    return {
        "el": geo,
        "x": float(geo.get("x", "0")),
        "y": float(geo.get("y", "0")),
        "w": float(geo.get("width", "0")),
        "h": float(geo.get("height", "0")),
    }


def bbox_intersects_segment(bx, by, bw, bh, x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    p = [-dx, dx, -dy, dy]
    q = [x1 - bx, bx + bw - x1, y1 - by, by + bh - y1]
    t0, t1 = 0.0, 1.0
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


def fix_file(filepath: str) -> tuple[int, int]:
    tree = ET.parse(filepath)
    root = tree.getroot()

    shapes = {}  # id -> cell
    edges = []

    for cell in root.iter("mxCell"):
        cid = cell.get("id", "")
        if cid in ("0", "1"):
            continue
        if cell.get("vertex") == "1":
            shapes[cid] = cell
        elif cell.get("edge") == "1":
            edges.append(cell)

    # Pass 1: Fix overlapping shapes
    overlap_fixes = 0
    shape_list = [(sid, s) for sid, s in shapes.items()
                  if "text" not in parse_style(s.get("style", ""))]

    for _ in range(3):  # max 3 iterations to resolve cascading
        fixed_any = False
        for i, (aid, a) in enumerate(shape_list):
            ag = get_geo(a)
            if ag is None:
                continue
            for bid, b in shape_list[i + 1:]:
                bg = get_geo(b)
                if bg is None:
                    continue

                # Compute overlap
                ox = max(0, min(ag["x"] + ag["w"], bg["x"] + bg["w"])
                         - max(ag["x"], bg["x"]))
                oy = max(0, min(ag["y"] + ag["h"], bg["y"] + bg["h"])
                         - max(ag["y"], bg["y"]))
                overlap = ox * oy
                if overlap <= 0:
                    continue

                # Skip containment (one fully inside other)
                a_in_b = (ag["x"] >= bg["x"] and ag["y"] >= bg["y"]
                          and ag["x"] + ag["w"] <= bg["x"] + bg["w"]
                          and ag["y"] + ag["h"] <= bg["y"] + bg["h"])
                b_in_a = (bg["x"] >= ag["x"] and bg["y"] >= ag["y"]
                          and bg["x"] + bg["w"] <= ag["x"] + ag["w"]
                          and bg["y"] + bg["h"] <= ag["y"] + ag["h"])
                if a_in_b or b_in_a:
                    continue

                # Skip container heuristic
                a_area = ag["w"] * ag["h"]
                b_area = bg["w"] * bg["h"]
                smaller = min(a_area, b_area)
                larger = max(a_area, b_area)
                if smaller > 0 and larger > 4 * smaller and overlap > 0.5 * smaller:
                    continue

                # Determine fix direction: push apart along shorter overlap axis
                gap = 20
                if ox < oy:
                    # Horizontal overlap — push right shape further right
                    if ag["x"] <= bg["x"]:
                        shift = ox + gap
                        bg["el"].set("x", f"{bg['x'] + shift:.1f}")
                        bg["x"] += shift
                    else:
                        shift = ox + gap
                        ag["el"].set("x", f"{ag['x'] + shift:.1f}")
                        ag["x"] += shift
                else:
                    # Vertical overlap — push lower shape further down
                    if ag["y"] <= bg["y"]:
                        shift = oy + gap
                        bg["el"].set("y", f"{bg['y'] + shift:.1f}")
                        bg["y"] += shift
                    else:
                        shift = oy + gap
                        ag["el"].set("y", f"{ag['y'] + shift:.1f}")
                        ag["y"] += shift

                overlap_fixes += 1
                fixed_any = True

        if not fixed_any:
            break

    # Pass 2: Fix remaining straight-line edges through shapes
    reroute_fixes = 0
    for edge in edges:
        style = parse_style(edge.get("style", ""))
        is_straight = (
            style.get("edgeStyle") == "none"
            or "edgeStyle" not in style
        )
        if not is_straight:
            continue

        src = shapes.get(edge.get("source", ""))
        tgt = shapes.get(edge.get("target", ""))
        if src is None or tgt is None:
            continue

        sg = get_geo(src)
        tg = get_geo(tgt)
        if sg is None or tg is None:
            continue

        x1 = sg["x"] + sg["w"] / 2
        y1 = sg["y"] + sg["h"] / 2
        x2 = tg["x"] + tg["w"] / 2
        y2 = tg["y"] + tg["h"] / 2

        crosses = False
        for sid, shape in shapes.items():
            if sid == edge.get("source") or sid == edge.get("target"):
                continue
            sty = parse_style(shape.get("style", ""))
            if "text" in sty:
                continue
            geo = get_geo(shape)
            if geo is None or geo["w"] == 0 or geo["h"] == 0:
                continue
            if bbox_intersects_segment(
                geo["x"], geo["y"], geo["w"], geo["h"], x1, y1, x2, y2
            ):
                crosses = True
                break

        if crosses:
            style["edgeStyle"] = "orthogonalEdgeStyle"
            style["rounded"] = "1"
            edge.set("style", build_style(style))
            reroute_fixes += 1

    ET.indent(tree, space="  ")
    tree.write(filepath, encoding="utf-8", xml_declaration=True)
    return overlap_fixes, reroute_fixes


def discover_files(arg):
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

    print(f"Fixing overlaps in {len(files)} diagram(s)...\n")

    total_o = 0
    total_r = 0
    for f in files:
        name = os.path.basename(f)
        o, r = fix_file(f)
        total_o += o
        total_r += r
        if o or r:
            parts = []
            if o:
                parts.append(f"{o} overlaps fixed")
            if r:
                parts.append(f"{r} edges rerouted")
            print(f"  {name}: {', '.join(parts)}")

    print(f"\nTotal: {total_o} overlaps fixed, {total_r} edges rerouted")


if __name__ == "__main__":
    main()
