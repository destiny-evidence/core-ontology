"""Draw a figure for each shape in docs/shapes.md, from the JSON-LD shown there.

Each shape in the catalogue sits between two markers and holds a JSON-LD
block:

    <!-- shape: NAME | text describing the figure -->
    ![text describing the figure](img/shapes/NAME.svg)
    ...a json code block...
    <!-- /shape -->

The figure is drawn from that block, so a picture cannot show something its
example does not say. Groups are rows (an Arm, or a subgroup within one);
times (or, where there is only one time, Variables) are columns; Findings sit to the right of what they compare.

Run this after changing a snippet. The tests fail if a figure is out of date.

    python docs/build_shape_figures.py
"""

import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent.parent
FIGURES = ROOT / "docs" / "img" / "shapes"
CATALOGUE = ROOT / "docs" / "shapes.md"
MARKER = re.compile(r"<!-- shape: (\S+) \|.*?```json\n(.*?)```.*?<!-- /shape -->", re.S)
NS = "https://vocab.evidence-repository.org/"

BOX_W, BOX_H, COL_GAP, ROW_GAP = 172, 54, 46, 44
FIND_W, FIND_GAP = 170, 70
LEFT, TOP, BOTTOM = 16, 58, 62
TYPES = {
    "betweenGroups": "between groups",
    "changeOverTime": "change over time",
    "differenceInDifferences": "difference in differences",
    "association": "association",
}
STYLE = """
  .bg { fill: #ffffff; }
  .obs { fill: #eef2f6; stroke: #b9c2cc; }
  .bench { fill: #fdf3e4; stroke: #c9a66b; }
  .find { fill: #e6eef9; stroke: #1d2530; }
  .empty { stroke-dasharray: 4 3; }
  .e { fill: none; stroke: #1d2530; stroke-width: 1.3; }
  .c { fill: none; stroke: #b4470f; stroke-width: 2.2; }
  text { font: 12px system-ui, -apple-system, "Segoe UI", sans-serif; fill: #1d2530; }
  .t { font-weight: 600; } .m { fill: #5d6877; } .lc { fill: #b4470f; font-weight: 600; }
  .hd { fill: #5d6877; font-size: 11px; letter-spacing: 0.06em; }
"""


def as_list(value) -> list:
    return [] if value is None else value if isinstance(value, list) else [value]


def index(node, found: dict) -> dict:
    """Every described node by @id, so a bare reference can be looked up."""
    if isinstance(node, dict):
        if "@id" in node and len(node) > 1:
            found[node["@id"]] = node
        for value in node.values():
            index(value, found)
    elif isinstance(node, list):
        for value in node:
            index(value, found)
    return found


def figures_for(doc: dict) -> str:
    nodes = index(doc, {})
    full = lambda n: nodes.get(n.get("@id"), n) if isinstance(n, dict) else {}  # noqa: E731

    # A row is a group: an Arm, a Population within one where an Observation states it, or the study as a whole.
    observations, groups = [], []  # (key, row, arm, observation)
    owners = as_list(doc.get("hasArm"))
    if "hasObservation" in doc:  # results about the study as a whole, held by the Investigation
        owners = owners + [{"name": "Whole study", "hasObservation": doc["hasObservation"]}]
    for number, arm in enumerate(owners):
        for obs in as_list(arm.get("hasObservation")):
            population = obs.get("hasPopulation")
            group = (number, population.get("@id", id(population)) if population else None)
            if group not in groups:
                groups.append(group)
            observations.append((obs.get("@id", id(obs)), groups.index(group), arm, obs))
    rows = len(groups)

    def label(obs: dict, prop: str, field: str) -> str:
        return full(obs.get(prop, {})).get(field, "")

    times = list(dict.fromkeys(label(o, "hasTimePoint", "name") for *_, o in observations))
    variables = list(dict.fromkeys(label(o, "measures", "name") for *_, o in observations))
    by_time = len(times) > 1 or len(variables) == 1
    headers = times if by_time else variables
    # With one Variable throughout, name it in every heading so the figure says what was measured.
    shared = variables[0] if by_time and len(variables) == 1 else ""

    boxes = {}  # key -> (x, y, w, h)
    out = []
    for column, text in enumerate(headers):
        x = LEFT + column * (BOX_W + COL_GAP) + BOX_W / 2
        out.append(f'<text class="hd" x="{x:g}" y="18" text-anchor="middle">{escape(" · ".join(part for part in (shared, text) if part).upper())}</text>')
    for key, row, arm, obs in observations:
        value = label(obs, "hasTimePoint", "name") if by_time else label(obs, "measures", "name")
        x = LEFT + headers.index(value) * (BOX_W + COL_GAP)
        y = TOP + row * (BOX_H + ROW_GAP)
        boxes[key] = (x, y, BOX_W, BOX_H)
        if "mean" in obs:
            stat = f"mean {obs['mean']:g}"
        elif "events" in obs:
            stat = f"{obs['events']} of {obs['n']}"
        else:
            stat = "no figures"
        title = arm.get("name", "Arm")
        if "hasPopulation" in obs:  # a subgroup: name it, and say which Arm it is part of
            title, stat = full(obs["hasPopulation"]).get("name", "Subgroup"), f"{title} · {stat}"
        empty = " empty" if stat.endswith("no figures") else ""
        out.append(f'<rect class="obs{empty}" x="{x}" y="{y}" width="{BOX_W}" height="{BOX_H}" rx="4"/>')
        out.append(f'<text class="t" x="{x + BOX_W / 2:g}" y="{y + 23}" text-anchor="middle">{escape(title)}</text>')
        out.append(f'<text class="m" x="{x + BOX_W / 2:g}" y="{y + 40}" text-anchor="middle">{escape(stat)}</text>')

    findings = as_list(doc.get("hasFinding"))
    # A Benchmark is not measured on anyone, so it gets a row of its own under the Observations.
    for finding in findings:
        benchmark = full(finding.get("comparator", {}))
        if benchmark.get("@type") == "Benchmark":
            x, y = LEFT, TOP + rows * (BOX_H + ROW_GAP)
            rows += 1
            boxes[benchmark["@id"]] = (x, y, BOX_W, BOX_H)
            out.append(f'<rect class="bench" x="{x}" y="{y}" width="{BOX_W}" height="{BOX_H}" rx="4"/>')
            out.append(f'<text class="t" x="{x + BOX_W / 2:g}" y="{y + 23}" text-anchor="middle">{escape(benchmark.get("name", "Benchmark"))}</text>')
            out.append(f'<text class="m" x="{x + BOX_W / 2:g}" y="{y + 40}" text-anchor="middle">fixed value {benchmark.get("comparatorValue", ""):g}</text>')
    key_of = lambda f: f.get("@id", id(f))  # noqa: E731
    by_key = {key_of(f): f for f in findings}
    targets = {key_of(f): [t["@id"] for t in as_list(f.get("compares"))] for f in findings}

    def depth(key) -> int:
        return 1 + max((depth(t) for t in targets[key] if t in by_key), default=0)

    obs_right = LEFT + len(headers) * (BOX_W + COL_GAP) - COL_GAP
    layers: dict = {}
    for finding in sorted(findings, key=lambda f: depth(key_of(f))):
        key, layer = key_of(finding), depth(key_of(finding))
        centres = [boxes[t][1] + boxes[t][3] / 2 for t in targets[key]]
        y = sum(centres) / len(centres) - BOX_H / 2
        while any(abs(y - other) < BOX_H + 12 for other in layers.get(layer, [])):
            y += BOX_H + 12
        layers.setdefault(layer, []).append(y)
        x = obs_right + FIND_GAP + (layer - 1) * (FIND_W + FIND_GAP)
        boxes[key] = (x, y, FIND_W, BOX_H)

    lanes: dict = {}
    edges = []
    for finding in findings:
        key = key_of(finding)
        fx, fy, fw, fh = boxes[key]
        comparator = finding.get("comparator", {}).get("@id")
        for target in targets[key]:
            tx, ty, tw, th = boxes[target]
            cls, head = ("c", "hc") if target == comparator else ("e", "he")
            if fx - (tx + tw) <= FIND_GAP + 1:  # next column along: a straight line
                sy = fy + fh / 2 + max(-fh / 2 + 8, min(fh / 2 - 8, (ty + th / 2 - fy - fh / 2) * 0.3))
                path = f"M{fx:g} {sy:g}L{tx + tw:g} {ty + th / 2:g}"
                below = fy + fh / 2 <= ty + th / 2  # keep the label on the side away from the line
                lx, ly, anchor = tx + tw + 12, ty + th / 2 + (20 if below else -12), "start"
            else:  # further away: go round, through the space above or below the row
                above = (ty - TOP) / (BOX_H + ROW_GAP) < rows / 2
                gutter = (above, ty)
                lane = lanes[gutter] = lanes.get(gutter, 0) + 1
                gy = ty - 8 - lane * 9 if above else ty + th + 8 + lane * 9
                start_x = fx + fw / 2 - 12 * (lane - 1)
                path = f"M{start_x:g} {fy if above else fy + fh:g}V{gy:g}H{tx + tw / 2:g}V{ty if above else ty + th:g}"
                lx, ly, anchor = (start_x + tx + tw / 2) / 2, (gy - 5 if above else gy + 14), "middle"
            edges.append(f'<path class="{cls}" d="{path}" marker-end="url(#{head})"/>')
            if target == comparator:
                edges.append(f'<text class="lc" x="{lx:g}" y="{ly:g}" text-anchor="{anchor}">comparator</text>')

    for finding in findings:
        x, y, w, h = boxes[key_of(finding)]
        kind = finding.get("comparisonType", {}).get("@id", "")[len(NS):]
        estimate = full(as_list(finding.get("hasEffectEstimate"))[0]) if finding.get("hasEffectEstimate") else {}
        if "pointEstimate" in estimate:
            result = f"estimate {estimate['pointEstimate']:g}"
        elif "testStatistic" in full(finding.get("hasHypothesisTest", {})):
            result = f"test statistic {full(finding['hasHypothesisTest'])['testStatistic']:g}"
        elif "description" in finding:
            result = "described in words"
        else:
            result = "no figures"
        empty = " empty" if result == "no figures" else ""
        out.append(f'<rect class="find{empty}" x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="4"/>')
        out.append(f'<text class="t" x="{x + w / 2:g}" y="{y + 23:g}" text-anchor="middle">{escape(TYPES.get(kind, "no comparison type"))}</text>')
        out.append(f'<text class="m" x="{x + w / 2:g}" y="{y + 40:g}" text-anchor="middle">{escape(result)}</text>')

    width = max(x + w for x, _, w, _ in boxes.values()) + LEFT
    height = max(y + h for _, y, _, h in boxes.values()) + BOTTOM
    legend = height - 16
    key_items = [f'<rect class="obs" x="{LEFT}" y="{legend - 10}" width="16" height="11" rx="2"/>',
                 f'<text class="m" x="{LEFT + 22}" y="{legend}">Observation</text>']
    if findings:
        key_items += [
            f'<rect class="find" x="{LEFT + 104}" y="{legend - 10}" width="16" height="11" rx="2"/>',
            f'<text class="m" x="{LEFT + 126}" y="{legend}">Finding</text>',
            f'<path class="e" d="M{LEFT + 184} {legend - 4}h24" marker-end="url(#he)"/>',
            f'<text class="m" x="{LEFT + 216}" y="{legend}">compares</text>',
        ]
    if any(" empty" in line for line in out):
        offset = LEFT + (290 if findings else 104)
        key_items += [f'<rect class="obs empty" x="{offset}" y="{legend - 10}" width="16" height="11" rx="2"/>',
                      f'<text class="m" x="{offset + 22}" y="{legend}">nothing reported</text>']
        width = max(width, offset + 140)
    if any('class="bench"' in line for line in out):
        offset = LEFT + 290
        key_items += [f'<rect class="bench" x="{offset}" y="{legend - 10}" width="16" height="11" rx="2"/>',
                      f'<text class="m" x="{offset + 22}" y="{legend}">Benchmark</text>']
        width = max(width, offset + 110)
    width = max(width, 330 if findings else 0)
    defs = ('<defs><marker id="he" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            '<path d="M0 0L10 5L0 10z" fill="#1d2530"/></marker>'
            '<marker id="hc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">'
            '<path d="M0 0L10 5L0 10z" fill="#b4470f"/></marker></defs>')
    body = "\n".join(out + edges + key_items)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" width="{width:g}" height="{height:g}">\n'
            f"<style>{STYLE}</style>\n{defs}\n"
            f'<rect class="bg" width="{width:g}" height="{height:g}"/>\n{body}\n</svg>\n')


def snippets() -> dict:
    """The JSON-LD shown for each shape in docs/shapes.md, by the shape's name."""
    return {name: json_ld for name, json_ld in MARKER.findall(CATALOGUE.read_text())}


def build() -> dict:
    return {f"{name}.svg": figures_for(json.loads(text)) for name, text in snippets().items()}


if __name__ == "__main__":
    FIGURES.mkdir(parents=True, exist_ok=True)
    for stale in FIGURES.glob("*.svg"):
        stale.unlink()
    for name, svg in build().items():
        (FIGURES / name).write_text(svg)
