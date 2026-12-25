#!/usr/bin/env python3
"""Validate out/signature.svg and out/stamp.svg against details.json.

Standard library only. Run from this folder: python3 check.py
Prints PASS and exits 0 when every check holds, otherwise prints each failure.
"""

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ALLOWED_NEUTRAL = {"#fff", "#ffffff", "white", "#000", "#000000", "black"}


def tag(el):
    return el.tag.split("}", 1)[-1]


def parse_size(value):
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)\s*", value or "")
    return (float(m.group(1)), float(m.group(2))) if m else None


def parse_num(value):
    m = re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*%?\s*", value or "")
    return float(m.group(1)) if m else None


def normalise_colour(value):
    v = (value or "").strip().lower()
    if v in ("", "none", "transparent", "currentcolor") or v.startswith("url("):
        return None
    return v


def check_svg(path, details, kind, errors):
    label = f"{kind}: {path.name}"
    if not path.exists():
        errors.append(f"{label}: file missing")
        return
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        errors.append(f"{label}: XML parse error: {exc}")
        return
    if tag(root) != "svg":
        errors.append(f"{label}: root element is <{tag(root)}>, not <svg>")
        return

    size = parse_size(details[kind]["size"])
    if size is None:
        errors.append(f"{label}: details size {details[kind]['size']!r} is not WxH")
        return
    W, H = size
    vb = root.get("viewBox")
    nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", vb or "")]
    if len(nums) != 4 or abs(nums[0]) > 0.01 or abs(nums[1]) > 0.01 \
            or abs(nums[2] - W) > 0.5 or abs(nums[3] - H) > 0.5:
        errors.append(f"{label}: viewBox {vb!r} should be '0 0 {W:g} {H:g}'")

    ink = details[kind]["ink"].strip().lower()
    ok_colours = {ink} | ALLOWED_NEUTRAL

    for bad in ("image", "script", "foreignObject"):
        if any(tag(el) == bad for el in root.iter()):
            errors.append(f"{label}: contains <{bad}>")

    texts, paths, shapes = [], 0, 0
    for el in root.iter():
        t = tag(el)
        if t == "path":
            paths += 1
        if t in ("circle", "ellipse", "line", "polygon", "polyline", "rect"):
            shapes += 1
        if t in ("text", "textPath", "tspan"):
            if el.text and el.text.strip():
                texts.append(el.text.strip())
        for attr, val in el.attrib.items():
            a = attr.split("}", 1)[-1]
            if a == "href" and val.strip() and not val.strip().startswith("#"):
                errors.append(f"{label}: external href {val!r}")
            if a in ("fill", "stroke", "stop-color", "flood-color", "color"):
                c = normalise_colour(val)
                if c and not c.startswith("var(") and c not in ok_colours:
                    errors.append(f"{label}: colour {val!r} is not the configured ink {ink!r}")
        if t == "style":
            css = (el.text or "").lower()
            for hexcode in re.findall(r"#[0-9a-f]{3,8}", css):
                if hexcode not in ok_colours:
                    errors.append(f"{label}: colour {hexcode!r} in <style> is not the configured ink {ink!r}")
            if "background" in css:
                errors.append(f"{label}: <style> sets a background")

    # No full-canvas opaque background rectangle outside defs/mask/filters.
    def walk(el, inside_defs=False):
        t = tag(el)
        if t in ("defs", "mask", "clipPath", "filter", "pattern", "symbol"):
            inside_defs = True
        if t == "rect" and not inside_defs:
            w_raw = el.get("width", "")
            h_raw = el.get("height", "")
            w = W if w_raw.strip().endswith("%") else parse_num(w_raw)
            h = H if h_raw.strip().endswith("%") else parse_num(h_raw)
            fill = normalise_colour(el.get("fill", ""))
            opacity = parse_num(el.get("opacity", "1"))
            if w is not None and h is not None and w >= W - 0.5 and h >= H - 0.5 \
                    and fill not in ("none", "transparent") and (opacity is None or opacity > 0):
                errors.append(f"{label}: full-canvas opaque <rect> found (background should be transparent)")
        for child in el:
            walk(child, inside_defs)
    walk(root)

    joined = " ".join(texts)
    if kind == "signature":
        if any(tag(el) in ("text", "textPath", "tspan") for el in root.iter()):
            errors.append(f"{label}: signature must use paths only, no <text>")
        total_d = sum(len(el.get("d", "")) for el in root.iter() if tag(el) == "path")
        if paths < 1 or total_d < 200:
            errors.append(f"{label}: needs substantial <path> strokes (found {paths} paths, {total_d} chars of d)")
        if shapes and not any(tag(el) in ("circle",) for el in root.iter()):
            pass  # dots/accents are fine
    else:
        required = [
            details["stamp"].get("company"),
            details["stamp"].get("registration"),
            details["stamp"].get("country"),
            details["stamp"].get("seal_label"),
        ]
        if details["stamp"].get("tagline"):
            required.append(details["stamp"]["tagline"])
        for text in required:
            if text and text not in joined:
                errors.append(f"{label}: text {text!r} not found in <text>/<textPath> content")
        if not details["stamp"].get("country") or not details["stamp"].get("seal_label"):
            errors.append(f"{label}: details.json stamp needs 'country' and 'seal_label'")
        if not texts:
            errors.append(f"{label}: stamp has no searchable text")
        if shapes + paths < 3:
            errors.append(f"{label}: stamp needs rings and an emblem made of shapes (found {shapes + paths})")


def main():
    errors = []
    details_path = ROOT / "details.json"
    try:
        details = json.loads(details_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL: cannot read details.json: {exc}")
        return 1
    for kind in ("signature", "stamp"):
        block = details.get(kind)
        if not isinstance(block, dict):
            errors.append(f"details.json: missing {kind!r} object")
            continue
        if not block.get("size") or not block.get("ink") or not block.get("output"):
            errors.append(f"details.json: {kind} needs size, ink and output")
            continue
        for field, value in block.items():
            if isinstance(value, str) and "[" in value and "]" in value:
                errors.append(f"details.json: {kind}.{field} is still a placeholder: {value!r}")
        check_svg(ROOT / block["output"], details, kind, errors)
    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        return 1
    print("PASS: signature and stamp SVGs match details.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
