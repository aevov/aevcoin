#!/usr/bin/env python3
"""Grade the aevcoin tree: every figure recomputed, every route resolved, every name allowed.

usage: python3 check_repo.py                 # the offline cells over out/
       python3 check_repo.py --links         # plus an HTTP read of every absolute route the outputs link
       python3 check_repo.py --selftest      # break each input a cell grades and require that cell to name it
       python3 check_repo.py --print         # reprint the derived figures and exit 0

The lane's claim is that nothing published here is typed in: `make_repo.py` computes every number
from the six constants in `src/facts.json` and fills every table from a facts record. This file
repeats each derivation with its own arithmetic and compares the result with the bytes the build
wrote, so a figure that stopped following its constant is a finding rather than a smaller publish.

Two grades are deliberately not delegated to the generator. The emission arithmetic is recomputed
here from `canonical` rather than by importing `derive()`, because a gate that calls the function it
is meant to check cannot see that function's defect. The link inventory is read out of the finished
files rather than out of `facts["links"]`, because a link that left the tree is the defect that
matters and a facts entry would still show it.

A cell is graded by at least one named mutant in `--selftest`, and the run fails if any cell has
none: a check no edit can break grades nothing.
"""
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SRC = os.path.join(HERE, "src")
GEN = os.path.join(HERE, "make_repo.py")

# Which directory holds the published bytes. In the authoring layout the build writes out/ and nothing else, so
# out/ is the tree. In the published repository the committed files sit beside this script and out/ is scratch a
# reader creates by running the recipe, so grading out/ there would compare the generator against itself and
# would never notice an edited committed file. The presence of a README at the script's own level tells the two
# layouts apart.
TREE = HERE if os.path.isfile(os.path.join(HERE, "README.md")) else OUT

# Directories walked but not published: repository metadata, Python's cache, the authoring lane's private
# inventory, and in a clone the scratch out/ the recipe itself writes.
SKIP = [".git", "__pycache__", "lane"] + (["out"] if TREE == HERE else [])
TREE_NAME = "the published tree" if TREE == HERE else "out/"

# What the published repository carries besides the 7 files the build writes: the two inputs, the two tools and
# the ignore rules. Any other path at the root of a clone is a file no recipe produced.
CARRIED = [".gitignore", "make_repo.py", "check_repo.py", "src/facts.json", "src/paper.md"]

TEXT_FILES = ["README.md", "EMISSION.md", "SUPERSEDED.md", "CITATION.bib", "LICENSE",
              "paper/aevcoin-waterchain.md", "figures/layer-map.svg"]

# Repos whose names may appear in published copy. Everything else in the estate is private, and a
# published anchor into it would disclose the private tree's shape even with no contents quoted.
PUBLIC_REPOS = {"aevov/aev-dev", "aevov/Aevov-Web3", "aevov/afolabi-unified-framework",
                "aevov/auf-papers", "aevov/acl-3.0", "aevov/quantum-web-standards",
                "aevov/quantum-internet", "aevov/quantum-lattice-cryptography",
                "aevov/bitcoin-node", "aevov/philosophy-of-intelligence",
                "aevov/physics-of-intelligence",
                "aevov/Afolabi-LBM-170B-Lattice", "aevov/aevcoin",
                "wpwakanda/aevcoin", "wpwakanda/auf-library", "wpwakanda/laws-of-sentience",
                "wpwakanda/quantum-typesafety", "wpwakanda/aevov-site",
                "aevov/cultural-structural-resonance",
                "aevov/opensi", "wpwakanda/opensi", "aevov/qns-specification"}

# Names and figures that must never reach a public surface live in lane/private-inventory.json, not
# in this file: publishing the inventory would disclose the private tree's shape, which is the
# thing being protected. When the file is absent, as it is in the published repository, the two
# cells below grade the rules that need no private knowledge and say so in their findings.
INV_PATH = os.path.join(HERE, "lane", "private-inventory.json")
INV = json.load(open(INV_PATH, encoding="utf-8")) if os.path.isfile(INV_PATH) else None

ALLOWED_HOSTS = {"github.com", "huggingface.co", "orcid.org", "doi.org", "web.archive.org",
                 "wpwakanda-opensi.static.hf.space"}

# Hub URL segments that name a surface type rather than an owner.
HUB_PREFIXES = ("spaces", "datasets", "models")

# A Space is addressed at its project root on huggingface.co: a page suffix under /spaces/ answers 404,
# because the Hub serves the Space's own routes there and not its files. Pages are cited on the static
# host instead, so a /spaces/owner/slug/page.html route in published copy is a dead route.
HUB_PAGE_ROUTE = re.compile(r"huggingface\.co/spaces/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"
                            r"(?:/[A-Za-z0-9_.-]+)*")

CELLS = ["TOKENS", "FIGURES", "SUMS", "DIVISION", "PRIVATE", "MONEY", "AUTHOR",
         "ROUTES", "URLTEXT", "ANCHORS", "TABLES", "RECORDS", "OPENSI", "SECREFS", "DATES",
         "FIGURE", "REGEN"]

# The two surfaces the platform placement must reach, and the day-month-year form the record's date is
# printed in. The formatter is written again here, as the emission arithmetic is: a gate that calls the
# generator's own helper cannot see that helper's defect.
OPENSI_SURFACES = ("paper/aevcoin-waterchain.md", "README.md")
MONTH_NAMES = ("", "January", "February", "March", "April", "May", "June", "July", "August",
               "September", "October", "November", "December")


def prose_date(iso):
    y, mo, d = (int(x) for x in iso.split("-"))
    return f"{d} {MONTH_NAMES[mo]} {y}"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load_files():
    files = {}
    for rel in TEXT_FILES:
        p = os.path.join(TREE, rel)
        if not os.path.isfile(p):
            continue
        files[rel] = open(p, encoding="utf-8").read()
    extra = set()
    carried = set(CARRIED) if TREE == HERE else set()
    for root, dirs, fs in os.walk(TREE):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for f in fs:
            rel = os.path.relpath(os.path.join(root, f), TREE)
            if rel not in files and rel not in carried:
                extra.add(rel)
    return files, sorted(extra)


def load_facts():
    return json.load(open(os.path.join(SRC, "facts.json"), encoding="utf-8"))


def recompute(c):
    """The six constants to every published figure, written again here on purpose."""
    cap = c["cap_aev"]
    dec = c["decimals"]
    bs = c["block_seconds"]
    eb = c["epoch_blocks"]
    pool = c["epoch_pool_aev"]
    hv = c["halving_epochs"]
    v = {
        "cap_base": cap * 10 ** dec,
        "pool_base": pool * 10 ** dec,
        "epoch_seconds": bs * eb,
        "epoch_days": bs * eb / 86400,
        "halving_days": hv * bs * eb / 86400,
        "period0": hv * pool,
        "per_block": pool * 10 ** dec // eb,
    }
    v["halving_years"] = v["halving_days"] / 365.25
    v["series"] = 2 * v["period0"]
    v["rem"] = v["pool_base"] - v["per_block"] * eb
    v["rows"] = []
    issued = 0.0
    for k in range(8):
        sub = pool / 2 ** k
        per = hv * sub
        issued += per
        v["rows"].append({"k": k, "from": k * hv, "to": (k + 1) * hv, "subsidy": sub,
                          "period": per, "issued": issued,
                          "share": 100.0 * issued / cap,
                          "years": (k + 1) * v["halving_years"]})
    return v


def fmt(x):
    return f"{x:,.6f}".rstrip("0").rstrip(".")


def code_ranges(text):
    """Markdown text outside fenced code blocks, as (line_number, text) pairs."""
    out, fence = [], False
    for i, line in enumerate(text.split("\n"), 1):
        if line.strip().startswith("```"):
            fence = not fence
            continue
        if not fence:
            out.append((i, line))
    return out


def links_in(text):
    """Every (label, target) markdown link outside code fences."""
    found = []
    for _n, line in code_ranges(text):
        for m in re.finditer(r"\[([^\]]*)\]\(([^)\s]+)\)", line):
            found.append((m.group(1), m.group(2)))
    return found


# ------------------------------------------------------------------ cells

def cell_TOKENS(files, facts, opts):
    bad = []
    for rel, text in files.items():
        for m in re.finditer(r"\{\{[^}\n]*\}\}", text):
            bad.append(f"{rel}: unresolved token {m.group(0)}")
    return bad


def cell_FIGURES(files, facts, opts):
    v = recompute(facts["canonical"])
    paper, emis = files["paper/aevcoin-waterchain.md"], files["EMISSION.md"]
    both = paper + "\n" + emis
    need = {
        "cap_base": f"{v['cap_base']:,}",
        "pool_base": f"{v['pool_base']:,}",
        "epoch_seconds": f"{v['epoch_seconds']:,}",
        "halving_days": f"{int(v['halving_days']):,}",
        "halving_years": f"{v['halving_years']:.2f}",
        "period0": f"{v['period0']:,}",
        "series": f"{v['series']:,}",
        "per_block": f"{v['per_block']:,}",
        "rem": f"{v['rem']:,}",
        "epoch_days": f"{v['epoch_days']:.0f}",
    }
    bad = ["%s (%s) not printed" % (k, want) for k, want in need.items() if want not in both]
    for r in v["rows"]:
        for want in (fmt(r["subsidy"]), fmt(r["period"]), fmt(r["issued"])):
            if want not in both:
                bad.append(f"emission row {r['k']} missing {want}")
        if f"{r['share']:.2f}" not in both:
            bad.append(f"emission row {r['k']} share {r['share']:.2f} not printed")
    # The two ruled-out readings, recomputed rather than trusted.
    wrong = 210000
    wy = wrong * v["epoch_days"] / 365.25
    exh = v["period0"] * 0 + facts["canonical"]["cap_aev"] / facts["canonical"]["epoch_pool_aev"]
    if f"{wy:,.1f}" not in both:
        bad.append(f"ruled-out halving span {wy:,.1f} years not printed")
    if f"{int(exh):,}" not in both:
        bad.append(f"cap-reach epoch {int(exh):,} not printed")
    brp = 50 * facts["canonical"]["epoch_blocks"]
    if f"{brp:,}" not in both:
        bad.append(f"per-block misreading pool {brp:,} AEV not printed")
    if f"{facts['canonical']['cap_aev'] / brp:.2f}" not in both:
        bad.append("per-block misreading epoch count not printed")
    # A schedule that does not close must not be published as one.
    if abs(v["series"] - facts["canonical"]["cap_aev"]) > 1e-9:
        bad.append("series sum does not equal the cap")
    return bad


def cell_SUMS(files, facts, opts):
    c = facts["canonical"]
    v = recompute(c)
    bad = []
    for rel in ("paper/aevcoin-waterchain.md", "EMISSION.md"):
        rows = []
        for line in files[rel].split("\n"):
            m = re.match(r"^\| (\d+) \| ([\d,]+)[–-]([\d,]+) \| ([\d.,]+) \| ([\d.,]+) \| "
                         r"([\d.,]+) \| ([\d.]+) \| ([\d.]+) \|$", line)
            if m:
                rows.append([x.replace(",", "") for x in m.groups()[1:]])
        if not rows:
            bad.append(f"{rel}: no emission rows parsed")
            continue
        run = 0.0
        for i, (lo, hi, sub, per, issued, years, share) in enumerate(rows):
            if int(hi) - int(lo) != c["halving_epochs"] or int(lo) != i * c["halving_epochs"]:
                bad.append(f"{rel} row {i}: epoch span {lo}-{hi} is not "
                           f"{c['halving_epochs']} epochs")
            want_sub = c["epoch_pool_aev"] / 2 ** i
            if abs(float(sub) - want_sub) > 1e-9:
                bad.append(f"{rel} row {i}: subsidy {sub} != {fmt(want_sub)}")
            if abs(float(per) - want_sub * c["halving_epochs"]) > 1e-9:
                bad.append(f"{rel} row {i}: period total {per} is not 210 x subsidy")
            run += float(per)
            if abs(run - float(issued)) > 1e-9:
                bad.append(f"{rel} row {i}: cumulative {issued} != running sum {fmt(run)}")
            if abs(float(share) - 100.0 * run / c["cap_aev"]) > 0.01:
                bad.append(f"{rel} row {i}: share {share} != {100.0 * run / c['cap_aev']:.2f}")
            want_years = round((i + 1) * v["halving_years"], 2)
            if abs(float(years) - want_years) > 1e-9:
                bad.append(f"{rel} row {i}: years from genesis {years} != {want_years:.2f}")
        tail = [ln for ln in files[rel].split("\n") if ln.startswith("| ∞")]
        if not tail or f"{c['cap_aev']:,}" not in tail[0]:
            bad.append(f"{rel}: the closing row does not print the cap")
        if run >= c["cap_aev"]:
            bad.append(f"{rel}: the printed periods already exceed the cap at {fmt(run)}")
    return bad


def cell_DIVISION(files, facts, opts):
    """Every surface that prints the epoch arithmetic must close on its own.

    Grading the concatenation would let one surface's correct line cover another surface's wrong
    one, which is the failure this cell exists to catch.
    """
    num = lambda x: int(x.replace(",", ""))
    c = facts["canonical"]
    v = recompute(c)
    bad = []
    seen_div = seen_dust = 0
    for rel in ("paper/aevcoin-waterchain.md", "EMISSION.md"):
        text = files[rel]
        m = re.search(r"([\d,]+) base units ÷ ([\d,]+) blocks = ([\d,]+) with remainder ([\d,]+)",
                      text)
        if m:
            seen_div += 1
            pool, blocks, per, rem = (num(x) for x in m.groups())
            if pool != v["pool_base"]:
                bad.append(f"{rel}: division line pool {pool} != {v['pool_base']}")
            if blocks != c["epoch_blocks"]:
                bad.append(f"{rel}: division line block count {blocks} != {c['epoch_blocks']}")
            if per * blocks + rem != pool:
                bad.append(f"{rel}: the printed division does not reproduce the pool")
            if per != v["per_block"] or rem != v["rem"]:
                bad.append(f"{rel}: division quotient/remainder {per} r {rem} != "
                           f"{v['per_block']} r {v['rem']}")
        d = re.search(r"([\d,]+) blocks per epoch carry ([\d,]+) base units and ([\d,]+) carry "
                      r"([\d,]+)", text)
        if d:
            seen_dust += 1
            hi, hiu, lo, lou = (num(x) for x in d.groups())
            if hi + lo != c["epoch_blocks"]:
                bad.append(f"{rel}: dust split {hi}+{lo} is not {c['epoch_blocks']} blocks")
            if hi * hiu + lo * lou != v["pool_base"]:
                bad.append(f"{rel}: dust split issues {hi * hiu + lo * lou}, not {v['pool_base']}")
            if hiu - lou != 1:
                bad.append(f"{rel}: the two per-block amounts differ by more than one base unit")
            if m:
                if hi != num(m.group(4)) or num(m.group(3)) + 1 != hiu:
                    bad.append(f"{rel}: the dust line disagrees with its own division line")
    if not seen_div:
        bad.append("no surface prints the epoch division line")
    if not seen_dust:
        bad.append("no surface prints the dust split")
    return bad


def cell_PRIVATE(files, facts, opts):
    bad = []
    for rel, text in files.items():
        for slug in (INV or {}).get("slugs", []):
            if slug in text:
                bad.append(f"{rel}: private slug {slug!r} published")
        for w in (INV or {}).get("words", []):
            for m in re.finditer(r"\b%s\b" % re.escape(w), text):
                bad.append(f"{rel}: private name {w!r} published")
        for m in re.finditer(r"github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)", text):
            if m.group(1) not in PUBLIC_REPOS:
                bad.append(f"{rel}: link to undeclared repo {m.group(1)}")
        for m in re.finditer(r"huggingface\.co/([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+)", text):
            seg = m.group(1).split("/")
            if seg[0] in HUB_PREFIXES:
                seg = seg[1:]
            surface = "/".join(seg[:2])
            if surface not in PUBLIC_REPOS:
                bad.append(f"{rel}: link to undeclared Hub surface {surface}")
    return bad


def cell_MONEY(files, facts, opts):
    bad = []
    for rel, text in files.items():
        for _n, line in code_ranges(text):
            if "$" in line:
                bad.append(f"{rel}:{_n}: currency figure published")
            for m in re.finditer(r"\b(?:USDS?|USD|US dollars?|dollars?|fiat|Bitcoin\s+price)\b",
                                line, re.I):
                if m.group(0) != "BTC":
                    bad.append(f"{rel}:{_n}: currency {m.group(0)!r} published")
            for pf in (INV or {}).get("figures", []):
                if pf in line:
                    bad.append(f"{rel}:{_n}: private planning figure {pf!r} published")
            m = re.search(r"\b\d[\d,]*\s*(?:per|/)\s*(?:AEV|token|coin)\b", line, re.I)
            if m:
                bad.append(f"{rel}:{_n}: rate-per-unit figure {m.group(0)!r}")
    return bad


def cell_AUTHOR(files, facts, opts):
    want = facts["designation"]["author"]
    bad = []
    for rel in ("paper/aevcoin-waterchain.md", "README.md", "CITATION.bib", "LICENSE"):
        if want not in files[rel]:
            bad.append(f"{rel}: author form {want!r} absent")
        for m in re.finditer(r"\b(Jesse|Yishai)\b", files[rel]):
            bad.append(f"{rel}: disallowed author form {m.group(0)!r}")
        if facts["designation"]["orcid"] not in files[rel]:
            bad.append(f"{rel}: ORCID absent")
    if "author       = {%s}" % want not in files["CITATION.bib"]:
        bad.append("CITATION.bib: author field does not carry the designated form")
    return bad


def cell_ROUTES(files, facts, opts):
    bad = []
    abs_urls = set()
    for rel, text in files.items():
        base = os.path.dirname(os.path.join(TREE, rel))
        for label, target in links_in(text):
            if not label.strip():
                bad.append(f"{rel}: empty link label for {target}")
            if target.startswith("http"):
                host = target.split("/")[2] if "://" in target else ""
                if not target.startswith("https://"):
                    bad.append(f"{rel}: non-https route {target}")
                elif host not in ALLOWED_HOSTS:
                    bad.append(f"{rel}: route to unlisted host {host}")
                abs_urls.add(target)
            elif target.startswith("#") or target.startswith("mailto:"):
                continue
            else:
                p = os.path.normpath(os.path.join(base, target.split("#")[0]))
                if not os.path.exists(p):
                    bad.append(f"{rel}: relative route {target} does not exist in the tree")
    if opts.get("links"):
        for url in sorted(abs_urls):
            rc = http_status(url)
            if rc is None:
                bad.append(f"route unread (network): {url}")
            elif rc >= 400:
                bad.append(f"route HTTP {rc}: {url}")
    return bad


def http_status(url):
    req = urllib.request.Request(url, method="GET",
                                 headers={"User-Agent": "Mozilla/5.0 (aevcoin-lane link read)"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return None


def cell_URLTEXT(files, facts, opts):
    bad = []
    for rel, text in files.items():
        if not rel.endswith(".md"):
            continue
        for n, line in code_ranges(text):
            rest = re.sub(r"\[[^\]]*\]\([^)\s]+\)", "", line)
            for m in re.finditer(r"https?://\S+", rest):
                bad.append(f"{rel}:{n}: bare URL outside a link: {m.group(0)[:48]}")
    return bad


def cell_ANCHORS(files, facts, opts):
    bad = []
    pat = re.compile(r"([A-Za-z0-9_./-]+\.(?:go|md|json|apl|qdl)):(\d+)(?:-(\d+))?")
    seen = set()
    for rel, text in files.items():
        for n, line in code_ranges(text):
            for m in pat.finditer(line):
                path, a, b = m.group(1), int(m.group(2)), m.group(3)
                seen.add(m.group(0))
                if b and int(b) < a:
                    bad.append(f"{rel}:{n}: anchor {m.group(0)} runs backwards")
                if path.endswith(".apl"):
                    bad.append(f"{rel}:{n}: anchor into a proprietary file {m.group(0)}")
    rc = facts["reference_config"]
    for _name, _val, where in rc["rows"]:
        m = re.search(r"([A-Za-z0-9_./-]+\.\w+):(\d+)(?:-(\d+))?", where)
        if not m:
            bad.append(f"reference row {_name!r} carries no file:line anchor ({where})")
        elif m.group(0) not in seen:
            bad.append(f"reference anchor {m.group(0)} never reaches the printed tree")
    if not seen:
        bad.append("no code anchor published, so the status table is unsupported")
    return bad


def cell_TABLES(files, facts, opts):
    bad = []
    for rel, text in files.items():
        if not rel.endswith(".md"):
            continue
        rows, start = [], None
        for n, line in enumerate(text.split("\n"), 1):
            if line.startswith("|"):
                if start is None:
                    start = n
                cells = re.sub(r"\\\|", "", line)
                rows.append((n, cells.count("|")))
            else:
                if rows:
                    widths = {w for _n, w in rows}
                    if len(widths) > 1:
                        bad.append("%s:%d: table columns %s disagree"
                                   % (rel, start, sorted(widths)))
                rows, start = [], None
        if rows:
            widths = {w for _n, w in rows}
            if len(widths) > 1:
                bad.append("%s:%d: table columns %s disagree" % (rel, start, sorted(widths)))
    return bad


def cell_RECORDS(files, facts, opts):
    bad = []
    paper = files["paper/aevcoin-waterchain.md"]
    sup = files["SUPERSEDED.md"]
    for r in facts["superseded"]:
        for field in ("id", "public_date", "symbol", "supply"):
            if r[field] not in sup:
                bad.append(f"SUPERSEDED.md: superseded row {r['id']} lost its {field} {r[field]!r}")
        if r["id"] not in paper:
            bad.append(f"paper: superseded row {r['id']} absent from section 13")
    if f"the {len(facts['superseded'])} earlier identities" not in files["README.md"]:
        bad.append("README.md: the superseded count does not match facts")
    for r in facts["provenance"]:
        if r["date"] not in paper:
            bad.append(f"paper: provenance date {r['date']} not printed")
        if r["establishes"] not in paper:
            bad.append(f"paper: provenance claim {r['establishes'][:40]!r} not printed")
    if facts["designation"]["date_utc"] not in paper.split("\n")[3]:
        bad.append("paper: the designation line lost its date")
    for r in facts["implemented"]:
        if r["verdict"] not in paper or r["verdict"] not in files["README.md"]:
            bad.append(f"status verdict {r['verdict']!r} does not reach both surfaces")
    for r in facts["references"]:
        if facts["links"][r["url"]] not in paper:
            bad.append(f"paper: reference {r['label']!r} not linked")
    return bad


def opensi_expect(facts):
    """What the placement must print, rebuilt from facts without reading the generator.

    Returns the routes in the order the placement carries them, the figures that make the pin
    checkable, and the sentences that carry the estate's own relation and the two boundaries.
    """
    o = facts["opensi"]
    rec = o["record"]
    lk = facts["links"]
    routes = [
        ("record route", lk["opensi_repo"]),
        ("pinned designation route",
         "https://github.com/%s/blob/%s/%s" % (o["repo"], rec["commit"], rec["path"])),
        ("space route", lk["opensi_space"]),
        ("page index route", lk["opensi_index"]),
        ("page conditions route", lk["opensi_conditions"]),
    ]
    figures = [
        ("commit", rec["commit"]),
        ("byte count", f"{rec['bytes']:,}"),
        ("digest", rec["digest"]),
        ("designation date", prose_date(o["date_utc"])),
    ]
    sentences = [o["relation"]] + [
        b.format(labels=f"{o['labels_read']:,}", login=o["login_taken"], profile=o["profile_taken"],
                 qns=o["qns_repo"], qns_route=o["qns_route"])
        for b in o["boundaries"]]
    return routes, figures, sentences


def opensi_clone_read(rec):
    """Re-read the designated record from the platform repository's own commit, off the network.

    None when this host carries no clone, which is the case in a fresh clone of this repository: the
    read is then named as not run by main() rather than counted as a zero it did not produce.

    The tip is read beside the writer commit because they answer different questions. The citation is of
    one file, so the commit it must name is the one that wrote that file, and the platform repository is
    committed to for other files besides it. A pin equal to the tip is therefore not evidence that the
    citation is current; it is evidence that the pin was taken from the head.
    """
    # This lane sits at scratch/aevcoin-repo/repo and the platform clone at scratch/opensi-repo, so the
    # relative depth is a property of where the tree was checked out and not of the read. Each candidate is
    # tried, and a tree with no clone nearby returns None rather than grading a figure it never fetched.
    clone = None
    for parent in ("..", "../..", "../../.."):
        probe = os.path.normpath(os.path.join(HERE, parent, "opensi-repo"))
        if os.path.isdir(os.path.join(probe, ".git")):
            clone = probe
            break
    if clone is None:
        return None
    out = {}
    for key, args in (("tip", ["rev-parse", "HEAD"]),
                      ("writer", ["log", "-1", "--format=%H", "--", rec["path"]]),
                      ("blob", ["show", "%s:%s" % (rec["commit"], rec["path"])])):
        try:
            r = subprocess.run(["git", "-C", clone] + args, capture_output=True, timeout=60)
        except Exception as exc:
            return {"error": f"{key} read raised {type(exc).__name__}"}
        if r.returncode != 0:
            return {"error": f"{key} read exited {r.returncode}"}
        out[key] = r.stdout
    return {"tip": out["tip"].decode().strip(),
            "writer": out["writer"].decode().strip(),
            "bytes": len(out["blob"]),
            "digest": sha(out["blob"])}


def opensi_served_read(facts, rec):
    """The same object read over the route a reader uses, so the pin is graded as served and not only as stored."""
    url = ("https://raw.githubusercontent.com/%s/%s/%s"
           % (facts["opensi"]["repo"], "main", rec["path"]))
    pinned = ("https://github.com/%s/blob/%s/%s"
              % (facts["opensi"]["repo"], rec["commit"], rec["path"]))
    body = http_get(url)
    return None if body is None else {"url": url, "pinned": pinned, "bytes": len(body),
                                      "digest": sha(body)}


def http_get(url):
    req = urllib.request.Request(url, method="GET",
                                 headers={"User-Agent": "Mozilla/5.0 (aevcoin-lane record read)"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read()
    except Exception:
        return None


def cell_OPENSI(files, facts, opts):
    """The platform designation's inbound placement, graded against the record it cites.

    Three reads, each with its own failure shape. The rendered surfaces must carry the five routes in
    the order the placement states them, because a placement that lost its route or its Space is an
    inbound link that no longer arrives. The pin's figures must be the figures facts records, because a
    commit sha typed into prose is the defect this lane exists to prevent. And the record must still be
    what its own commit holds, read from the platform repository's clone here, because a pinned citation
    whose figures drifted is a citation to a document nobody publishes.
    """
    o = facts["opensi"]
    rec = o["record"]
    routes, figures, sentences = opensi_expect(facts)
    bad = []
    for rel in OPENSI_SURFACES:
        text = files[rel]
        # A sentence is graded on the line a reader sees it on: the build refills prose at 96 columns,
        # so a sentence spans several source lines and a raw substring test would report it missing.
        flat = re.sub(r"\s+", " ", text)
        order, complete = [], True
        for tag, url in routes:
            at = text.find("](%s)" % url)
            if at < 0:
                complete = False
                bad.append(f"{rel}: the Open SI placement lost its {tag} {url}")
            order.append(at)
        if complete and order != sorted(order):
            bad.append(f"{rel}: the Open SI placement lost the order of its routes")
        for name, want in figures:
            # Graded on the joined text for the same reason the sentences are: the build refills prose,
            # so a figure can straddle a wrap boundary while still reading correctly to a reader. A
            # figure that disagrees with facts is still caught, only not one line at a time.
            if want not in flat:
                bad.append(f"{rel}: the Open SI figure {name} is not the recorded value {want!r}")
        for s in sentences:
            if s not in flat:
                bad.append(f"{rel}: the Open SI placement lost its sentence {s[:44]!r}")
        for m in HUB_PAGE_ROUTE.finditer(text):
            if o["space"].split("/")[1] in m.group(0).lower():
                bad.append(f"{rel}: Hub page route {m.group(0)} resolves nowhere, since a Space is "
                           "addressed at its project root and its pages are cited on the static host")
    live = opensi_clone_read(rec)
    if live and "error" in live:
        bad.append(f"opensi record drift: {live['error']}")
    if live and "error" not in live:
        if live["writer"] != rec["commit"]:
            bad.append(f"opensi record drift: {rec['path']}'s writer commit in the platform clone is "
                       f"{live['writer'][:12]} and its tip is {live['tip'][:12]}, but the record pins "
                       f"{rec['commit'][:12]}, so the citation names a commit that did not write the file it routes")
        if live["bytes"] != rec["bytes"]:
            bad.append(f"opensi record drift: {rec['path']} at the pinned commit is {live['bytes']} "
                       f"bytes, the tree prints {rec['bytes']:,}")
        if live["digest"] != rec["digest"]:
            bad.append("opensi record drift: the digest of the record at the pinned commit is not the "
                       "SHA-256 the tree prints")
    if opts.get("links"):
        served = opensi_served_read(facts, rec)
        if served is None:
            bad.append("opensi record unread over the network: the served read did not run")
        elif served["bytes"] != rec["bytes"] or served["digest"] != rec["digest"]:
            bad.append(f"opensi record drift: {served['url']} serves {served['bytes']} bytes, digest "
                       f"{served['digest'][:16]}…, the tree prints {rec['bytes']:,} and "
                       f"{rec['digest'][:16]}…")
    return bad


def cell_SECREFS(files, facts, opts):
    paper = files["paper/aevcoin-waterchain.md"]
    heads = {int(m.group(1)) for m in re.finditer(r"(?m)^## (\d+)\.", paper)}
    bad = []
    for m in re.finditer(r"section[s]? (\d+)|\b§(\d+)", paper):
        num = int(m.group(1) or m.group(2))
        if num not in heads:
            bad.append(f"reference to section {num} has no heading")
    got = [int(m.group(1)) for m in re.finditer(r"(?m)^## (\d+)\.", paper)]
    if got != list(range(1, len(got) + 1)):
        bad.append(f"section numbering is not contiguous: {got}")
    n = len(got)
    if f"{n} sections" not in files["README.md"]:
        bad.append(f"README.md: section count {n} not carried into the contents table")
    return bad


def cell_DATES(files, facts, opts):
    des = datetime.date.fromisoformat(facts["designation"]["date_utc"])
    # The revision date is the ceiling: a read stamp of a cited record may postdate the designation,
    # a date nothing in the tree revises may not.
    rev = facts["designation"].get("revised_utc", facts["designation"]["date_utc"])
    bar = datetime.date.fromisoformat(rev)
    bad = []
    for rel, text in files.items():
        for m in re.finditer(r"(20\d\d)-(\d\d)-(\d\d)", text):
            d = datetime.date(*map(int, m.groups()))
            if d > bar:
                bad.append(f"{rel}: date {m.group(0)} is after the revision date {bar.isoformat()}")
        if rel == "CITATION.bib" and not re.search(r"year\s+= \{%s\}" % des.year, text):
            bad.append("CITATION.bib: year does not match the designation")
    stale = ["2026-11", "18 decimals or 1,000,000,000 units", "four different descriptions",
             "The three differences", "three mint conditions", "three burn conditions"]
    for s in stale:
        if s in files["paper/aevcoin-waterchain.md"]:
            bad.append(f"paper: stale string {s!r} republished")
    f = facts["floors"]
    for key, val in f.items():
        if val.split("T")[0] not in files["paper/aevcoin-waterchain.md"]:
            bad.append(f"paper: floor {key} ({val}) not printed")
    if rev not in files["paper/aevcoin-waterchain.md"]:
        bad.append(f"paper: the ceiling date {rev} is printed nowhere, so nothing published "
                   "carries the revision the other dates are graded against")
    return bad


def cell_FIGURE(files, facts, opts):
    svg = files["figures/layer-map.svg"]
    bad = []
    try:
        ET.fromstring(svg)
    except ET.ParseError as e:
        return [f"figures/layer-map.svg: not well-formed XML: {e}"]
    c = facts["canonical"]
    for want in (f"{c['cap_aev']:,}", str(c["decimals"]), str(c["odu_coordinates"]),
                 c["symbol"], c["consensus"], facts["designation"]["author"],
                 facts["designation"]["date_utc"]):
        if want not in svg:
            bad.append(f"figure does not carry {want!r}")
    if svg.count("<text") < 10:
        bad.append("figure has fewer text nodes than the layer map defines")
    return bad


def cell_REGEN(files, facts, opts):
    tmp = tempfile.mkdtemp(prefix="aevcoin-regen-")
    try:
        shutil.copytree(SRC, os.path.join(tmp, "src"))
        shutil.copy(GEN, os.path.join(tmp, "make_repo.py"))
        r = subprocess.run([sys.executable, os.path.join(tmp, "make_repo.py")],
                           capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            return ["make_repo.py exited %d: %s" % (r.returncode, r.stderr.strip()[:200])]
        rebuilt = {}
        for line in r.stdout.strip().split("\n"):
            rel = line.split("\t")[0]
            p = os.path.join(tmp, "out", rel)
            rebuilt[rel] = sha(open(p, "rb").read())
        bad = []
        for rel, digest in rebuilt.items():
            if rel not in files:
                bad.append(f"{rel}: built but not published")
            elif digest != sha(files[rel].encode("utf-8")):
                bad.append(f"{rel}: published bytes are not the bytes the generator writes")
        for rel in files:
            if rel not in rebuilt:
                bad.append(f"{rel}: published but not rebuilt")
        return bad
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ------------------------------------------------------------------ runner

def run_all(files, facts, opts):
    results = []
    for tag in CELLS:
        findings = globals()["cell_" + tag](files, facts, opts)
        results.append((tag, findings))
    return results


def print_derived():
    v = recompute(load_facts()["canonical"])
    print(f"epoch {v['epoch_days']:.0f} d · halving {v['halving_years']:.2f} y · "
          f"series {v['series']:,} of cap {v['cap_base'] // 10**6:,} · "
          f"per block {v['per_block']:,} rem {v['rem']:,}")
    for r in v["rows"]:
        print(f"  k={r['k']} epochs {r['from']}-{r['to']} subsidy {fmt(r['subsidy'])} "
              f"period {fmt(r['period'])} issued {fmt(r['issued'])} {r['share']:.2f}%")


def selftest():
    facts = load_facts()
    files, _extra = load_files()
    graded = set()
    fails = []

    def mut(name, cell_name, mutated_files, needle, mutated_facts=None):
        """Require the cell to report the subject of the edit, not merely to report something."""
        graded.add(cell_name)
        got = globals()["cell_" + cell_name](mutated_files, mutated_facts or facts, {})
        hit = [f for f in got if needle in f]
        if not got:
            print(f"  {cell_name:<9} {name:<32} NOT DETECTED")
        elif not hit:
            print(f"  {cell_name:<9} {name:<32} DETECTED FOR THE WRONG REASON: {got[0][:56]}")
        else:
            print(f"  {cell_name:<9} {name:<32} named: {hit[0][:56]}")
        return bool(hit)

    def cp(rel, fn):
        d = dict(files)
        d[rel] = fn(d[rel])
        return d

    def ws_sub(t, old, new):
        """Cut a phrase the build may have wrapped across two lines.

        The published prose is refilled at WRAP_AT, so a bound sentence's words straddle newlines. A
        literal replace would then change nothing and the mutant would report a clean cell for the
        wrong reason, so every space in the phrase is read as any run of whitespace.
        """
        return re.sub(r"\s+".join(re.escape(w) for w in old.split()), new, t, count=1)

    print("selftest: each mutant must be named by the cell that grades it")
    c = facts["canonical"]
    v = recompute(c)
    # Read from the record, not typed: a typed figure stops matching the bytes once the record reaches it.
    cap_fmt = f"{c['cap_aev']:,}"
    sub_fmt = fmt(c["epoch_pool_aev"] / 2)
    sub_edited_fmt = fmt(c["epoch_pool_aev"] / 2 - 1)
    dust_fmt = f"{v['rem']:,} blocks per epoch carry {v['per_block'] + 1:,}"
    dust_edited_fmt = f"{v['rem'] + 1:,} blocks per epoch carry {v['per_block'] + 1:,}"
    checks = []

    f2 = dict(files); f2["README.md"] += "\n{{LEFTOVER}}\n"
    checks.append(mut("unresolved token", "TOKENS", f2, "{{LEFTOVER}}"))
    checks.append(mut("published cap figure removed", "FIGURES",
                      fmt_bad_removal(files, recompute(facts["canonical"])["cap_base"]),
                      "not printed"))
    checks.append(mut("subsidy cell edited", "SUMS",
                      cp("EMISSION.md", lambda t: t.replace(f"| {sub_fmt} |",
                                                            f"| {sub_edited_fmt} |", 1)),
                      "subsidy"))
    checks.append(mut("dust split edited", "DIVISION",
                      cp("EMISSION.md", lambda t: t.replace(dust_fmt, dust_edited_fmt)),
                      "dust split"))
    checks.append(mut("undeclared route added", "PRIVATE",
                      cp("README.md", lambda t: t + "\nMirror at "
                         "https://github.com/somebody/elsewhere.\n"),
                      "undeclared repo"))
    checks.append(mut("price line added", "MONEY",
                      cp("paper/aevcoin-waterchain.md",
                         lambda t: t + "\nThe token trades at 12 US dollars per AEV.\n"),
                      "currency"))
    checks.append(mut("author form changed", "AUTHOR",
                      cp("README.md", lambda t: t.replace(facts["designation"]["author"],
                                                           "Jesse Afolabi")),
                      "Jesse"))
    checks.append(mut("dead relative route", "ROUTES",
                      cp("README.md", lambda t: t.replace("(EMISSION.md)", "(NOPE.md)")),
                      "NOPE.md"))
    checks.append(mut("bare URL inserted", "URLTEXT",
                      cp("paper/aevcoin-waterchain.md",
                         lambda t: t + "\nSee https://github.com/aevov/aevcoin for the record.\n"),
                      "bare URL"))
    checks.append(mut("anchor runs backwards", "ANCHORS",
                      cp("paper/aevcoin-waterchain.md",
                         lambda t: t.replace("calculator.go:66-67", "calculator.go:67-66")),
                      "backwards"))
    checks.append(mut("table cell gains a pipe", "TABLES",
                      cp("SUPERSEDED.md", lambda t: t.replace("| DRAFT-AVC |", "| DRAFT|AVC |", 1)),
                      "disagree"))
    checks.append(mut("superseded row field lost", "RECORDS",
                      cp("SUPERSEDED.md", lambda t: t.replace(facts["superseded"][0]["supply"], "X AEV")),
                      "lost its"))
    os_anchor = "github.com/aevov/opensi/blob/"
    os_rec = facts["opensi"]["record"]
    # The paper carries a second link to the record in its reference list, so the needle there is the
    # pinned designation route, which only the placement prints. The index has no reference list, so the
    # plain record route is the needle there.
    checks.append(mut("opensi placement deleted from the paper", "OPENSI",
                      cp("paper/aevcoin-waterchain.md", lambda t: drop_block(t, os_anchor)),
                      "placement lost its pinned designation route"))
    checks.append(mut("opensi placement deleted from the index", "OPENSI",
                      cp("README.md", lambda t: drop_block(t, os_anchor)),
                      "placement lost its record route"))
    checks.append(mut("opensi pin moved", "OPENSI",
                      cp("paper/aevcoin-waterchain.md",
                         lambda t: t.replace(os_rec["commit"],
                                             os_rec["commit"][:-1] + ("1" if os_rec["commit"][-1] != "1"
                                                                      else "2"))),
                      "figure commit is not the recorded value"))
    # The platform repository is committed to for files other than the cited one, so its tip is a commit this
    # record's citation must not name. This row moves the recorded pin to that tip and requires the drift cell to
    # say so; it aborts instead of running when the two commits are the same, because then it would retype nothing.
    os_live = opensi_clone_read(os_rec)
    if os_live and "error" not in os_live:
        if os_live["tip"] == os_rec["commit"]:
            raise SystemExit("the platform clone's tip is the pinned commit %s, so the row below retypes nothing and "
                             "grades nothing" % os_rec["commit"][:12])
        head_facts = json.loads(json.dumps(facts))
        head_facts["opensi"]["record"]["commit"] = os_live["tip"]
        checks.append(mut("opensi record pinned at the clone's tip", "OPENSI", files,
                          "did not write the file it routes", mutated_facts=head_facts))
    checks.append(mut("hub page route planted", "OPENSI",
                      cp("README.md", lambda t: t.replace(
                          "## What this repository does not contain",
                          "Pages of the platform Space are read at "
                          "[conditions](https://huggingface.co/spaces/wpwakanda/opensi/conditions.html)."
                          "\n\n## What this repository does not contain", 1)),
                      "Hub page route"))
    # The four figures and the bound sentences each get their own cut, so a cell that graded only the
    # routes would report NOT DETECTED here rather than passing for the wrong reason.
    checks.append(mut("opensi byte count aged", "OPENSI",
                      cp("README.md", lambda t: ws_sub(t, f"{os_rec['bytes']:,} bytes", "3,902 bytes")),
                      "figure byte count is not the recorded value"))
    checks.append(mut("opensi digest altered", "OPENSI",
                      cp("paper/aevcoin-waterchain.md",
                         lambda t: t.replace(os_rec["digest"],
                                             hashlib.sha256(b"designation").hexdigest())),
                      "figure digest is not the recorded value"))
    checks.append(mut("opensi condition-summary route repointed", "OPENSI",
                      cp("README.md", lambda t: t.replace(
                          "https://wpwakanda-opensi.static.hf.space/conditions.html",
                          "https://wpwakanda-opensi.static.hf.space/index.html")),
                      "lost its page conditions route"))
    checks.append(mut("opensi non-exclusion bound turned into an exclusion", "OPENSI",
                      cp("README.md", lambda t: ws_sub(t, "is not contested there",
                                                      "is reserved to this estate alone")),
                      "placement lost its sentence"))
    checks.append(mut("opensi labels claimed instead of disclaimed", "OPENSI",
                      cp("paper/aevcoin-waterchain.md",
                         lambda t: ws_sub(t, "The estate holds none of the",
                                          "The estate holds all of the")),
                      "placement lost its sentence"))
    checks.append(mut("opensi naming direction reversed", "OPENSI",
                      cp("README.md", lambda t: ws_sub(t, "the naming runs one way",
                                                      "the naming runs both ways")),
                      "placement lost its sentence"))
    checks.append(mut("opensi rhythm bound dropped", "OPENSI",
                      cp("paper/aevcoin-waterchain.md",
                         lambda t: ws_sub(t, "carry an original rhythm and colour arrangement",
                                          "carry the estate's page form")),
                      "placement lost its sentence"))
    checks.append(mut("section reference orphaned", "SECREFS",
                      cp("paper/aevcoin-waterchain.md", lambda t: t.replace("section 12",
                                                                            "section 19")),
                      "no heading"))
    checks.append(mut("future date published", "DATES",
                      cp("paper/aevcoin-waterchain.md", lambda t: t + "\nRead back on 2027-01-04.\n"),
                      "after the revision date"))
    checks.append(mut("revision date erased from the paper", "DATES",
                      cp("paper/aevcoin-waterchain.md",
                         lambda t: t.replace(facts["designation"]["revised_utc"], "2026-12-11")),
                      "ceiling date"))
    checks.append(mut("figure loses the cap", "FIGURE",
                      cp("figures/layer-map.svg", lambda t: t.replace(cap_fmt, "0")),
                      "does not carry"))
    checks.append(mut("published bytes edited", "REGEN",
                      cp("README.md", lambda t: t + "\nhand edit\n"),
                      "not the bytes the generator writes"))

    missing = [c for c in CELLS if c not in graded]
    if missing:
        fails.append("cells with no mutant: " + ", ".join(missing))
    if not all(checks):
        fails.append("a mutant passed ungraded")
    print("selftest: %d/%d cells broken by a named edit, %d findings"
          % (len(graded), len(CELLS), len(fails)))
    for f in fails:
        print("  FAIL " + f)
    return 1 if fails else 0


def drop_block(text, anchor):
    """Cut the paragraph carrying an anchor out of a surface, as an editor who deleted the placement would.

    Splitting on blank lines rather than on the placement's own words keeps the mutant honest: it deletes
    the block a reader would see removed, whatever sentence the lane later rewrites inside it.
    """
    return "\n\n".join(b for b in text.split("\n\n") if anchor not in b)


def fmt_bad_removal(files, value):
    """Erase every printed copy of one derived figure, as an editor who fixed one table would."""
    d = dict(files)
    s = f"{value:,}"
    d["EMISSION.md"] = d["EMISSION.md"].replace(s, "0")
    d["paper/aevcoin-waterchain.md"] = d["paper/aevcoin-waterchain.md"].replace(s, "0")
    return d


def main(argv):
    opts = {"links": "--links" in argv}
    if "--selftest" in argv:
        return selftest()
    if "--print" in argv:
        print_derived()
        return 0
    facts = load_facts()
    files, extra = load_files()
    if not files:
        print("no built tree: run python3 make_repo.py first")
        return 1
    results = run_all(files, facts, opts)
    width = max(len(t) for t in CELLS)
    bad = 0
    for tag, findings in results:
        state = "PASS" if not findings else f"FAIL ({len(findings)})"
        print(f"{tag:<{width}}  {state}")
        for f in findings[:12]:
            print("    - " + f)
        bad += len(findings)
    for rel in extra:
        print("UNBUILT   stray file in %s: %s" % (TREE_NAME, rel))
        bad += 1
    if INV:
        print("inventory   %d slugs, %d words, %d figures graded"
              % (len(INV.get("slugs", [])), len(INV.get("words", [])),
                 len(INV.get("figures", []))))
    else:
        print("inventory   absent: name and figure inventories not graded, routes still declared")
    live = opensi_clone_read(facts["opensi"]["record"])
    if live and "error" not in live:
        print("opensi      record re-read from the platform clone: %s bytes, SHA-256 %s"
              % (live["bytes"], live["digest"]))
    else:
        print("opensi      no clone at ../opensi-repo: the placement and its figures are graded, "
              "the live record read did not run")
    print("%s  %d findings over %d cells, tree %s"
          % ("PASS" if bad == 0 else "FAIL", bad, len(CELLS),
             ", ".join("%s %s" % (r, sha(files[r].encode())[:16]) for r in sorted(files))))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
