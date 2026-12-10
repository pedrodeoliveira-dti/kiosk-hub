#!/usr/bin/env python3
"""Build the kiosk graph: one graphify graph for the hub and VMS.Kiosk.Mobile, with no LLM.

Run it with graphify's own interpreter (it imports graphify), from anywhere:

    "$(head -1 "$(command -v graphify)" | tr -d '#!')" -I .claude/skills/kiosk-graph/scripts/build_graph.py [--if-stale | --status]

What goes in (all deterministic, zero tokens):
  - code in the app repo (Kotlin, Swift, Gradle, scripts) and the hub's scripts: graphify AST;
  - every Markdown file in the hub and the app repo: graphify's structural Markdown extractor
    (headings, links, code-span mentions resolved to the code symbols they name);
  - Gherkin .feature files: features, scenarios, @screen-/@req-/@lane-/@task- tags, and quoted on-screen copy
    linked to the string that holds it (graphify does not read .feature files);
  - Android strings*.xml (values/) and iOS .xcstrings: one node per key, Android <-> iOS key parity,
    and the code files that use each key (graphify reads neither format).
What stays out: the wrapper lane, CI pipelines, secrets and Firebase configs, asset-catalog Contents.json,
images, spreadsheets and HTML.

Output: <hub>/graphify-out/ (gitignored): graph.json, GRAPH_REPORT.md, kiosk-graph-state.json.
The app repo gets <repo>/graphify-out/ with symlinks to those files, hidden by the repo's local
.git/info/exclude, so `graphify query` works from inside the repo and nothing there is committed.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

try:
    from graphify.detect import detect
    from graphify.extract import extract
    from graphify.build import build_from_json
    from graphify.cluster import cluster, score_all
    from graphify.analyze import god_nodes, surprising_connections, suggest_questions
    from graphify.report import generate
    from graphify.export import to_json
except ImportError:
    sys.exit("graphify is not importable: run this with graphify's interpreter "
             "(head -1 \"$(command -v graphify)\") or install it with `uv tool install graphifyy`.")

HUB = Path(__file__).resolve().parents[4]
OUT = HUB / "graphify-out"
GRAPH = OUT / "graph.json"
REPORT = OUT / "GRAPH_REPORT.md"
STATE = OUT / "kiosk-graph-state.json"
LABELS = OUT / ".graphify_labels.json"  # graphify's exporters read community names from here, not from graph.json
LOCK = OUT / ".kiosk-graph.lock"
LINKED = ("graph.json", "GRAPH_REPORT.md", "kiosk-graph-state.json", "graph.html", "GRAPH_TREE.html")
APP = "VMS.Kiosk.Mobile"
EXCLUDED_LANES = ("wrapper",)  # legacy WebView app, out of scope unless a work item names it
EXCLUDE_GLOBS = [  # matched against hub-relative paths
    "{repo}/.vms-proxy/*", "{repo}/azure-pipelines*", "{repo}/shared/secrets/*", "{repo}/.claude/worktrees/*",
    "*google-services.json", "*GoogleService-Info.plist", "*.jks", "*.keystore", "*.p12", "*.mobileprovision",
    "*local.properties", "*/Contents.json", "*graphify-out/*",
]
KEEP_SUFFIX = {".kt", ".kts", ".swift", ".py", ".sh", ".md", ".yml", ".yaml", ".json", ".js", ".gradle"}
TAG_PREFIXES = ("@screen-", "@req-", "@lane-", "@task-")
SCENARIO_KW = ("Scenario:", "Scenario Outline:", "Scenario Template:", "Example:")
STEP_KW = ("Given ", "When ", "Then ", "And ", "But ", "* ")
MAX_COPY_OWNERS = 4  # quoted copy is linked only when at most this many string keys hold that exact text


def log(msg: str) -> None:
    print(f"[kiosk-graph] {msg}", flush=True)


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def git(repo: Path, *args: str) -> str:
    try:
        return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def load_config() -> tuple[Path, str, list[str], str]:
    cfg = json.loads((HUB / "workspace.config.json").read_text(encoding="utf-8"))
    app = cfg["repos"][APP]
    repo = (HUB / app["path"]).resolve()
    try:
        repo_rel = repo.relative_to(HUB).as_posix()
    except ValueError:
        sys.exit(f"{APP} is at {repo}, outside the hub root: the kiosk graph is rooted at the hub and cannot include it.")
    excluded = [app["lanes"][lane] for lane in EXCLUDED_LANES if lane in app.get("lanes", {})]
    mock = cfg["repos"].get("Mockoon", {})
    mock_path = (HUB / mock["path"]).resolve() if mock else None
    if mock_path is None:
        mockoon = "not configured"
    elif not mock_path.exists():
        mockoon = f"not cloned at {mock['path']}"
    else:
        mockoon = f"not included: {mock['path']} is outside the hub root"
    return repo, repo_rel, excluded, mockoon


# ---------- freshness ----------

def tree_fingerprint(root: Path) -> str:
    """HEAD + every changed/untracked path with its mtime: cheap, and moves on any edit or branch switch."""
    if not (root / ".git").exists():
        newest = max((p.stat().st_mtime for p in root.rglob("*.md") if APP not in p.parts and "graphify-out" not in p.parts), default=0)
        return f"nogit:{newest}"
    parts = [git(root, "rev-parse", "HEAD")]
    for line in git(root, "status", "--porcelain=v1", "-uall").splitlines():
        path = root / line[3:].split(" -> ")[-1].strip('"')
        try:
            parts.append(f"{line}:{path.stat().st_mtime_ns}")
        except OSError:
            parts.append(line)
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()


def fingerprint(repo: Path) -> str:
    try:
        from importlib.metadata import version
        gv = version("graphifyy")
    except Exception:
        gv = "?"
    builder = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    return hashlib.sha256(f"{gv}|{builder}|{tree_fingerprint(repo)}|{tree_fingerprint(HUB)}".encode()).hexdigest()


# ---------- corpus ----------

def excluded(rel: str, globs: list[str]) -> bool:
    return any(fnmatch.fnmatch(rel, g) for g in globs)


def collect(repo: Path, globs: list[str]) -> list[Path]:
    files: set[Path] = set()
    for root in (HUB, repo):  # each scan honours that tree's own .gitignore
        found = detect(root, cache_root=HUB)
        for cat in ("code", "document"):
            for f in found["files"].get(cat, []):
                p = Path(f).resolve()
                if p.suffix in KEEP_SUFFIX and not excluded(p.relative_to(HUB).as_posix(), globs):
                    files.add(p)
    return sorted(files)


def listed(root: Path, *patterns: str) -> list[Path]:
    """Tracked + untracked-but-not-ignored files of a git tree matching the patterns."""
    out = git(root, "ls-files", "-co", "--exclude-standard", "--", *patterns)
    return [root / line for line in out.splitlines() if line]


def node(nid: str, label: str, rel: str, line: int = 1, file_type: str = "document", **extra) -> dict:
    return {"id": nid, "label": label, "file_type": file_type, "source_file": rel,
            "source_location": f"L{line}", "_origin": "ast", **extra}


def edge(src: str, tgt: str, relation: str, rel: str, line: int = 1, confidence: str = "EXTRACTED") -> dict:
    return {"source": src, "target": tgt, "relation": relation, "confidence": confidence,
            "source_file": rel, "source_location": f"L{line}", "weight": 1.0, "_origin": "ast"}


# ---------- strings (Android values/strings*.xml, iOS .xcstrings) ----------

def pair_key(k: str) -> str:  # same join as kiosk-translation's strings_tables.py
    return k.replace("_", "").lower()


def parse_strings(repo: Path, globs: list[str]) -> tuple[list, list, dict, dict]:
    nodes, edges = [], []
    android: dict[str, str] = {}           # key -> node id
    ios: dict[str, list[tuple[str, str]]] = {}  # key -> [(table, node id)]: a key may live in several tables
    texts: dict[str, list[str]] = {}       # visible text -> node ids
    for path in listed(repo, "*strings*.xml"):
        rel = path.relative_to(HUB).as_posix()
        if "/values/" not in rel or excluded(rel, globs):
            continue  # default locale only
        fid = "strfile_" + slug(rel)
        nodes.append(node(fid, path.name, rel, file_type="code"))
        src = path.read_text(encoding="utf-8", errors="replace")
        try:
            root = ET.fromstring(src)
        except ET.ParseError as e:
            log(f"skipped {rel}: {e}")
            continue
        for el in root:
            if el.tag not in ("string", "plurals") or not el.get("name"):
                continue
            key = el.get("name")
            text = "".join(el.itertext()) if el.tag == "string" else next(("".join(i.itertext()) for i in el if i.get("quantity") == "other"), "")
            text = text.strip().strip('"').replace("\\'", "'")
            nid = f"str_android_{slug(key)}"
            if nid in android.values():
                continue
            m = re.search(rf'name="{re.escape(key)}"', src)
            line = src.count("\n", 0, m.start()) + 1 if m else 1
            nodes.append(node(nid, f'{key} "{text[:60]}"', rel, line, file_type="code", string_key=key, text=text, platform="android"))
            edges.append(edge(fid, nid, "contains", rel, line))
            android[key] = nid
            texts.setdefault(text, []).append(nid)
    for path in listed(repo, "*.xcstrings"):
        rel = path.relative_to(HUB).as_posix()
        if excluded(rel, globs):
            continue
        fid = "strfile_" + slug(rel)
        nodes.append(node(fid, path.name, rel, file_type="code"))
        src = path.read_text(encoding="utf-8", errors="replace")
        try:
            data = json.loads(src)
        except json.JSONDecodeError as e:
            log(f"skipped {rel}: {e}")
            continue
        lang = data.get("sourceLanguage", "en")
        for key, entry in (data.get("strings") or {}).items():
            loc = (entry.get("localizations") or {}).get(lang, {})
            unit = loc.get("stringUnit") or (((loc.get("variations") or {}).get("plural") or {}).get("other") or {}).get("stringUnit") or {}
            text = (unit.get("value") or key).strip()
            nid = f"str_ios_{slug(path.stem)}_{slug(key)}"
            m = re.search(rf'^\s*"{re.escape(key)}"\s*:', src, re.M)
            line = src.count("\n", 0, m.start()) + 1 if m else 1
            nodes.append(node(nid, f'{key} "{text[:60]}"', rel, line, file_type="code", string_key=key, text=text, platform="ios", table=path.stem))
            edges.append(edge(fid, nid, "contains", rel, line))
            ios.setdefault(key, []).append((path.stem, nid))
            texts.setdefault(text, []).append(nid)
    by_pair = {pair_key(k): nid for k, nid in android.items()}
    for key, entries in ios.items():
        if pair_key(key) in by_pair:
            for _, nid in entries:
                edges.append(edge(by_pair[pair_key(key)], nid, "same_string_key", "", 1))
    return nodes, edges, {"android": android, "ios": ios}, texts


def string_usages(files: list[Path], file_ids: dict[str, str], keys: dict) -> list[dict]:
    edges = []
    android_re = re.compile(r"\b(?:R|Res)\.(?:string|plurals)\.(\w+)")
    symbol_re = re.compile(r"\.(\w+)\.(\w+)\b")  # generated catalog symbol: .Agreement.agreementActionAgree
    literal_re = re.compile(r'"(\w+)"')             # String(localized: "key", table: ...)
    for path in files:
        if path.suffix not in (".kt", ".swift"):
            continue
        rel = path.relative_to(HUB).as_posix()
        fid = file_ids.get(rel)
        if not fid:
            continue
        seen = set()
        for i, text in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if path.suffix == ".kt":
                targets = [keys["android"][k] for k in android_re.findall(text) if k in keys["android"]]
            else:
                targets = [nid for t, k in symbol_re.findall(text) for table, nid in keys["ios"].get(k, []) if table == t]
                targets += [nid for k in literal_re.findall(text) for _, nid in keys["ios"].get(k, [])]
            for t in targets:
                if t not in seen:
                    seen.add(t)
                    edges.append(edge(fid, t, "uses_string", rel, i))
    return edges


# ---------- Gherkin ----------

def parse_gherkin(repo: Path, globs: list[str], texts: dict) -> tuple[list, list]:
    nodes, edges, tag_nodes = [], [], {}
    paths = listed(repo, "*.feature") + listed(HUB, "*.feature")
    for path in sorted(set(paths)):
        rel = path.relative_to(HUB).as_posix()
        if excluded(rel, globs):
            continue
        fid = "gherkin_" + slug(rel)
        nodes.append(node(fid, path.name, rel, node_kind="page"))
        feature, current, pending, n = None, None, [], 0

        def tag(owner: str, tags: list[str], line: int) -> None:
            for t in tags:
                if t.startswith(TAG_PREFIXES):
                    tid = "gherkin_tag_" + slug(t)
                    if tid not in tag_nodes:
                        tag_nodes[tid] = {"id": tid, "label": t, "file_type": "concept", "source_file": "",
                                          "source_location": "", "_origin": "ast"}
                    edges.append(edge(owner, tid, "tagged_with", rel, line))

        for i, raw in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            s = raw.split(" #")[0].strip() if raw.strip().startswith("@") else raw.strip()
            if not s or s.startswith("#"):
                continue
            if s.startswith("@"):
                pending += s.split()
                continue
            if s.startswith("Feature:"):
                feature = current = f"{fid}_feature"
                nodes.append(node(feature, s, rel, i, node_kind="heading", gherkin="feature", tags=" ".join(pending)))
                edges.append(edge(fid, feature, "contains", rel, i))
                tag(feature, pending, i)
            elif s.startswith(SCENARIO_KW) and feature:
                n += 1
                current = f"{fid}_s{n}_{slug(s.split(':', 1)[1])[:60]}"
                nodes.append(node(current, s, rel, i, node_kind="heading", gherkin="scenario", tags=" ".join(pending)))
                edges.append(edge(feature, current, "contains", rel, i))
                tag(current, pending, i)
            elif s.startswith(STEP_KW) and current:
                for quoted in re.findall(r'"([^"<>]{2,})"', s):
                    owners = texts.get(quoted.strip(), [])
                    if len(owners) > MAX_COPY_OWNERS:
                        continue  # generic copy ("Cancel", "Next") would tie every scenario to every screen
                    for sid in owners:
                        edges.append(edge(current, sid, "mentions_copy", rel, i, confidence="INFERRED"))
            pending = []
    return nodes + list(tag_nodes.values()), edges


# ---------- labels, links, state ----------

_NOISE = re.compile(r"/src/[A-Za-z]+/(kotlin|swift)/com/isn/vms/kiosk|/src/[A-Za-z]+/(kotlin|swift)")


def community_labels(G, communities: dict, repo_rel: str) -> dict[int, str]:
    labels, used = {}, Counter()
    for cid, members in communities.items():
        dirs = Counter()
        for m in members:
            sf = G.nodes[m].get("source_file") or ""
            if sf:
                d = os.path.dirname(sf)
                d = d[len(repo_rel) + 1:] if d.startswith(repo_rel + "/") else ("hub/" + d if d else "hub")
                dirs[_NOISE.sub("", d)] += 1
        top = dirs.most_common(1)[0][0] if dirs else "concepts"
        segs = top.split("/")
        name = segs[0] + (": " + "/".join(segs[1:][-2:]) if len(segs) > 1 else "")
        used[name] += 1
        labels[cid] = name if used[name] == 1 else f"{name} ({used[name]})"
    return labels


def render_html() -> None:
    """The two browser views: graph.html (communities, since the graph is past graphify's 5000-node limit)
    and GRAPH_TREE.html (folders -> files -> symbols). Both read LABELS for community names."""
    for args in (["export", "html", "--graph", str(GRAPH)],
                 ["tree", "--graph", str(GRAPH), "--label", f"kiosk-hub + {APP}"]):
        try:
            r = subprocess.run([sys.executable, "-I", "-m", "graphify", *args], cwd=HUB,
                               capture_output=True, text=True, timeout=600)
        except (OSError, subprocess.SubprocessError) as e:
            log(f"graphify {' '.join(args[:2])} failed: {e}")
            continue
        if r.returncode != 0:
            log(f"graphify {' '.join(args[:2])} failed: {(r.stderr or r.stdout).strip()[-300:]}")


def link_into_repo(repo: Path) -> list[str]:
    notes = []
    target_dir = repo / "graphify-out"
    target_dir.mkdir(exist_ok=True)
    for name in LINKED:
        link = target_dir / name
        want = os.path.relpath(OUT / name, target_dir)
        if link.is_symlink():
            if os.readlink(link) == want:
                continue
            link.unlink()
        elif link.exists():
            notes.append(f"{link} is a real file, left alone (remove it to share the hub graph)")
            continue
        link.symlink_to(want)
    exclude = git(repo, "rev-parse", "--git-path", "info/exclude")
    if exclude:
        path = Path(exclude) if os.path.isabs(exclude) else repo / exclude
        current = path.read_text(encoding="utf-8") if path.exists() else ""
        if "/graphify-out/" not in current.split():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(current.rstrip("\n") + ("\n" if current else "") +
                            "# kiosk-hub graph (symlinks to the hub's graphify-out), local only\n/graphify-out/\n",
                            encoding="utf-8")
            notes.append(f"added /graphify-out/ to {path}")
    return notes


def status() -> int:
    if not STATE.exists():
        print("No kiosk graph yet. Build it with this script (no flags).")
        return 1
    s = json.loads(STATE.read_text(encoding="utf-8"))
    repo, _, _, _ = load_config()
    stale = s.get("fingerprint") != fingerprint(repo)
    print(json.dumps({**{k: v for k, v in s.items() if k != "fingerprint"}, "stale": stale}, indent=2))
    return 0


def acquire_lock() -> bool:
    OUT.mkdir(exist_ok=True)
    try:
        fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        if time.time() - LOCK.stat().st_mtime < 900:
            return False
        LOCK.unlink(missing_ok=True)  # a build that died more than 15 minutes ago
        fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.write(fd, str(os.getpid()).encode())
    os.close(fd)
    return True


def build(repo: Path, repo_rel: str, excluded_lanes: list[str], mockoon: str, fp: str) -> None:
    t0 = time.time()
    globs = [g.format(repo=repo_rel) for g in EXCLUDE_GLOBS] + [f"{repo_rel}/{lane}/*" for lane in excluded_lanes]
    files = collect(repo, globs)
    log(f"{len(files)} files ({sum(f.suffix == '.md' for f in files)} Markdown)")
    res = extract(files, cache_root=HUB, root=HUB)
    file_ids = {n["source_file"]: n["id"] for n in res["nodes"]
                if n.get("source_location") == "L1" and n.get("label") == Path(n.get("source_file", "")).name}
    s_nodes, s_edges, keys, texts = parse_strings(repo, globs)
    g_nodes, g_edges = parse_gherkin(repo, globs, texts)
    u_edges = string_usages(files, file_ids, keys)
    res["nodes"] += s_nodes + g_nodes
    res["edges"] += s_edges + g_edges + u_edges
    G = build_from_json(res, root=str(HUB), directed=False)
    if G.number_of_nodes() == 0:
        sys.exit("extraction produced no nodes; graph left unchanged")
    communities = cluster(G)
    cohesion = score_all(G, communities)
    labels = community_labels(G, communities, repo_rel)
    gods, surprises = god_nodes(G), surprising_connections(G, communities)
    questions = suggest_questions(G, communities, labels)
    commit = git(repo, "rev-parse", "HEAD")
    tmp = OUT / "graph.json.tmp"
    to_json(G, communities, str(tmp), force=True, built_at_commit=commit, community_labels=labels)
    os.replace(tmp, GRAPH)
    detection = {"total_files": len(files), "total_words": 0,
                 "files": {"code": [str(f) for f in files if f.suffix != ".md"], "document": [str(f) for f in files if f.suffix == ".md"]}}
    REPORT.with_suffix(".tmp").write_text(
        generate(G, communities, cohesion, labels, gods, surprises, detection, {"input": 0, "output": 0}, str(HUB),
                 suggested_questions=questions), encoding="utf-8")
    os.replace(REPORT.with_suffix(".tmp"), REPORT)
    LABELS.write_text(json.dumps({str(k): v for k, v in labels.items()}, ensure_ascii=False), encoding="utf-8")
    render_html()

    def side(n: str) -> str:
        sf = G.nodes[n].get("source_file") or ""
        return "" if not sf else ("repo" if sf.startswith(repo_rel + "/") else "hub")
    cross = sum(1 for u, v in G.edges() if {side(u), side(v)} == {"hub", "repo"})
    rel_count = Counter(d.get("relation") for _, _, d in G.edges(data=True))
    state = {
        "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "repo": {"path": repo_rel, "branch": git(repo, "rev-parse", "--abbrev-ref", "HEAD"), "commit": commit,
                 "uncommitted_files": len(git(repo, "status", "--porcelain").splitlines())},
        "hub_commit": git(HUB, "rev-parse", "HEAD") if (HUB / ".git").exists() else None,
        "counts": {"files": len(files), "markdown": sum(f.suffix == ".md" for f in files),
                   "gherkin_scenarios": sum(1 for n in g_nodes if n.get("gherkin") == "scenario"),
                   "string_keys": sum(1 for n in s_nodes if n.get("string_key")),
                   "string_usages": len(u_edges), "nodes": G.number_of_nodes(), "edges": G.number_of_edges(),
                   "communities": len(communities), "hub_repo_edges": cross,
                   "same_string_key": rel_count.get("same_string_key", 0), "mentions_copy": rel_count.get("mentions_copy", 0)},
        "excluded": [f"{repo_rel}/{lane}/ (lane)" for lane in excluded_lanes] + [g.format(repo=repo_rel) for g in EXCLUDE_GLOBS]
                    + ["images, PDFs, spreadsheets, HTML"],
        "mockoon": mockoon,
        "seconds": round(time.time() - t0, 1),
        "fingerprint": fp,
    }
    STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")
    c = state["counts"]
    log(f"{c['nodes']} nodes, {c['edges']} edges, {c['hub_repo_edges']} hub<->repo edges, "
        f"{c['gherkin_scenarios']} scenarios, {c['string_keys']} string keys in {state['seconds']}s "
        f"({state['repo']['branch']} @ {commit[:9]})")


def main() -> int:
    ap = argparse.ArgumentParser(description="Build the kiosk graph (hub + VMS.Kiosk.Mobile), no LLM.")
    ap.add_argument("--if-stale", action="store_true", help="skip when nothing changed since the last build")
    ap.add_argument("--status", action="store_true", help="print what the current graph covers and whether it is stale")
    a = ap.parse_args()
    if a.status:
        return status()
    repo, repo_rel, excluded_lanes, mockoon = load_config()
    if not repo.exists():
        log(f"{APP} is not cloned at {repo_rel}; nothing to build")
        return 1
    for note in link_into_repo(repo):  # first: the exclude entry changes the repo's status, which is hashed next
        log(note)
    fp = fingerprint(repo)
    if a.if_stale and GRAPH.exists() and STATE.exists():
        if json.loads(STATE.read_text(encoding="utf-8")).get("fingerprint") == fp:
            log("up to date")
            return 0
    if not acquire_lock():
        log("another build is running")
        return 0
    try:
        build(repo, repo_rel, excluded_lanes, mockoon, fp)
    finally:
        LOCK.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
