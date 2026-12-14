#!/usr/bin/env python3
"""Build the aevcoin repository tree from src/facts.json and src/paper.md.

All published numbers are computed here from the six canonical constants. Nothing in out/
is written by hand, so a change to a constant moves every derived figure with it.
"""
import hashlib
import json
import os
import re
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
OUT = os.path.join(HERE, "out")

facts = json.load(open(os.path.join(SRC, "facts.json"), encoding="utf-8"))
C = facts["canonical"]
D = facts["designation"]
F = facts["floors"]
L = dict(facts["links"])
L["quantum_lattice_crypto"] = L["qnc"]
L["bic_node"] = L["bitcoin_node"]

# The platform designation is cited by a route pinned to the object it reads, so the blob route is
# built from the recorded commit here: a pin that moved moves the route, and no sentence carries a
# commit sha typed apart from the record it names.
OS = facts["opensi"]
OS_REC = OS["record"]
L["opensi_designation"] = (
    f"https://github.com/{OS['repo']}/blob/{OS_REC['commit']}/{OS_REC['path']}")

YEAR_DAYS = 365.25
YEAR = D["date_utc"].split("-")[0]
MONTHS = {1: "jan", 2: "feb", 3: "mar", 4: "apr", 5: "may", 6: "jun",
          7: "jul", 8: "aug", 9: "sep", 10: "oct", 11: "nov", 12: "dec"}
MONTHS_LONG = {1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June",
               7: "July", 8: "August", 9: "September", 10: "October", 11: "November",
               12: "December"}


def n(x):
    return f"{x:,}"


def long_date(iso):
    """An ISO date from facts, printed in the day-month-year form the estate's dated rows use."""
    y, mo, da = (int(x) for x in iso.split("-"))
    return f"{da} {MONTHS_LONG[mo]} {y}"


def q(x):
    """Thousands-separated decimal that keeps every place the halved schedule produces."""
    return f"{x:,.6f}".rstrip("0").rstrip(".")


def derive():
    cap = C["cap_aev"]
    dec = C["decimals"]
    bs = C["block_seconds"]
    eb = C["epoch_blocks"]
    pool = C["epoch_pool_aev"]
    hv = C["halving_epochs"]

    cap_base = cap * 10**dec
    pool_base = pool * 10**dec
    epoch_seconds = bs * eb
    epoch_days = epoch_seconds / 86400
    halving_days = hv * epoch_days
    halving_years = halving_days / YEAR_DAYS
    period0 = hv * pool
    series = 2 * period0

    wrong_hv = 210000
    wrong_years = wrong_hv * epoch_days / YEAR_DAYS
    exhaust_epochs = cap / pool
    exhaust_years = exhaust_epochs * epoch_days / YEAR_DAYS
    wrong_mult = (wrong_hv * pool) / cap

    alt_per_block = 50
    block_reader_pool = alt_per_block * eb
    block_reader_epochs = cap / block_reader_pool
    block_reader_days = block_reader_epochs * epoch_days

    per_block = pool_base // eb
    rem = pool_base - per_block * eb
    hi_blocks, lo_blocks = rem, eb - rem

    rows = []
    issued = 0
    for k in range(8):
        subsidy = pool / 2**k
        total = hv * subsidy
        issued += total
        rows.append({
            "k": k,
            "from_epoch": k * hv,
            "to_epoch": (k + 1) * hv,
            "years_at_end": (k + 1) * halving_years,
            "subsidy_aev": subsidy,
            "period_aev": total,
            "issued_aev": issued,
            "share_of_cap": 100.0 * issued / cap,
        })

    return {
        "cap": cap, "dec": dec, "cap_base": cap_base, "pool_base": pool_base,
        "block_seconds": bs, "epoch_blocks": eb, "epoch_pool_aev": pool,
        "halving_epochs": hv, "epoch_seconds": epoch_seconds,
        "epoch_days": epoch_days, "halving_days": halving_days,
        "halving_years": halving_years, "period0": period0, "series": series,
        "wrong_hv": wrong_hv, "wrong_years": wrong_years,
        "exhaust_epochs": exhaust_epochs, "exhaust_years": exhaust_years,
        "wrong_mult": wrong_mult, "block_reader_pool": block_reader_pool,
        "block_reader_epochs": block_reader_epochs,
        "block_reader_days": block_reader_days,
        "per_block": per_block, "rem": rem, "hi_blocks": hi_blocks,
        "lo_blocks": lo_blocks, "rows": rows,
        "alt_per_block": alt_per_block,
    }


V = derive()

CSR = facts["csr"]
CSR_REC = CSR["record"]
SEL = facts["selector"]
W4 = facts["web4_prior_block"]
LANGS_USED = CSR["languages_in_use"]
CSR_CHANNELS = LANGS_USED ** 2

# Arithmetic closure: the published distribution must reproduce the epoch pool exactly.
assert V["hi_blocks"] * (V["per_block"] + 1) + V["lo_blocks"] * V["per_block"] == V["pool_base"]
assert abs(V["series"] - V["cap"]) < 1e-9
assert V["hi_blocks"] + V["lo_blocks"] == V["epoch_blocks"]
_running = 0.0
for _r in V["rows"]:
    _running += _r["period_aev"]
    assert abs(_running - _r["issued_aev"]) < 1e-9, _r["k"]
    assert abs(_r["period_aev"] - _r["subsidy_aev"] * V["halving_epochs"]) < 1e-9, _r["k"]
assert CSR_CHANNELS == LANGS_USED ** 2
# The designated language record's own section table scores 8 rows as 6 plus 2; the paper quotes it.
assert CSR_REC["sections"] == CSR_REC["sections_specified"] + CSR_REC["sections_theoretical"]
assert re.fullmatch(r"[0-9a-f]{40}", CSR_REC["commit"]), "csr record commit is not a full id"
# The record is cited with a read stamp, so the document carries a revision date that has to follow
# the date its identity was designated.
assert D["revised_utc"] >= D["date_utc"], "revision date precedes the designation date"
assert CSR_REC["read"].startswith(D["revised_utc"]), "the record read stamp is not the revision date"
# The platform record is cited by a pinned route, so the two figures that make the pin checkable are
# graded by shape before either reaches a sentence: a short sha is not a pin and a truncated digest is
# not a digest. The byte count is printed as a thousands-separated number, so it has to be an integer.
assert re.fullmatch(r"[0-9a-f]{40}", OS_REC["commit"]), "opensi record commit is not a full id"
assert re.fullmatch(r"[0-9a-f]{64}", OS_REC["digest"]), "opensi record digest is not a full sha256"
assert isinstance(OS_REC["bytes"], int) and OS_REC["bytes"] > 0, "opensi record byte count is not a count"
assert OS["date_utc"] >= D["date_utc"], "the platform designation predates this designation"
assert re.fullmatch(r"[a-z0-9.-]+", OS["host"]), "opensi page host is not a hostname"
# Each boundary sentence is a template filled from the same record it describes, so a label count that
# stopped matching its inventory is a build failure rather than a stale sentence.
BOUNDARIES = [b.format(labels=n(OS["labels_read"]), login=OS["login_taken"],
                       profile=OS["profile_taken"], qns=OS["qns_repo"],
                       qns_route=OS["qns_route"]) for b in OS["boundaries"]]
assert "{" not in "".join(BOUNDARIES), "an opensi boundary sentence kept an unfilled placeholder"
# Both surfaces print the same three bound sentences, so a record that dropped one is a build failure
# here rather than a placement that reads short after publication.
assert len(BOUNDARIES) == 3, f"the opensi placement expects 3 bound sentences, facts carries {len(BOUNDARIES)}"

CAP_CHECK = (
    f"sum over k of {n(V['halving_epochs'])} epochs × {n(V['epoch_pool_aev'])} AEV ÷ 2^k "
    f"= 2 × {n(V['period0'])} = {n(int(V['series']))} AEV = the declared cap"
)
DIVISION_LINE = (
    f"{n(V['pool_base'])} base units ÷ {n(V['epoch_blocks'])} blocks "
    f"= {n(V['per_block'])} with remainder {n(V['rem'])}"
)
DUST_LINE = (
    f"{n(V['hi_blocks'])} blocks per epoch carry {n(V['per_block'] + 1)} base units and "
    f"{n(V['lo_blocks'])} carry {n(V['per_block'])}"
)


def table_canonical():
    body = [
        ("Name", C["name"], "designation " + D["date_utc"]),
        ("Ticker", C["symbol"], "continuous with the public record of 2025-11-20"),
        ("Decimals", n(C["decimals"]), "fixed-width integer balances"),
        ("Supply cap", n(C["cap_aev"]) + " AEV", "Bitcoin-derived monetary policy"),
        ("Block interval", str(C["block_seconds"]) + " seconds", "lattice epoch cadence"),
        ("Epoch length", n(C["epoch_blocks"]) + " blocks", str(int(V["epoch_days"])) + " days"),
        ("First epoch pool", n(C["epoch_pool_aev"]) + " AEV", "halving schedule, section 5"),
        ("Halving interval", str(C["halving_epochs"]) + " epochs", f"{V['halving_years']:.2f} years"),
        ("Consensus", C["consensus"], "replaces Proof-of-Contribution as the name"),
        ("Address width", str(C["address_bytes"]) + " bytes", "20-byte account form"),
        ("Record layer", C["record_layer"], C["record_layer_basis"]),
        ("Odù address space", str(C["odu_coordinates"]) + " coordinates", "block hash determines exactly one"),
    ]
    out = ["| Property | Canonical value | Basis |", "|---|---|---|"]
    for a, b, c in body:
        out.append(f"| {a} | {b} | {c} |")
    return "\n".join(out)


CANONICAL_PREAMBLE = (
    "The identity below is the canonical one from " + D["date_utc"] + ". Where an earlier "
    "estate document disagrees with it, section 13 lists that document, its date and what "
    "changed. Where an unrelated party uses the same word, section 11 records it.\n"
)


def table_emission():
    out = [
        "| Halving period | Epochs | Subsidy (AEV/epoch) | Period total (AEV) | Cumulative issued (AEV) | Years from genesis | % of cap |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in V["rows"]:
        out.append(
            f"| {r['k']} | {n(r['from_epoch'])}–{n(r['to_epoch'])} | "
            f"{q(r['subsidy_aev'])} | {q(r['period_aev'])} | {q(r['issued_aev'])} | "
            f"{r['years_at_end']:.2f} | {r['share_of_cap']:.2f} |"
        )
    out.append(
        f"| ∞ | — | — | — | {n(int(V['series']))} | — | 100.00 |"
    )
    return "\n".join(out)


def table_btc():
    shared = "; ".join(facts["btc"]["shared"])
    out = ["", "Shared with Bitcoin: " + shared + ".", ""]
    for i, d in enumerate(facts["btc"]["different"], 1):
        out.append(f"{i}. {d}")
    return "\n".join(out)


def table_collisions():
    out = [
        "| Name | Other party in use | Earliest verifiable date | Read | What the estate claims |",
        "|---|---|---|---|---|",
    ]
    for r in facts["collisions"]:
        out.append(
            f"| {r['name']} | {r['party']} | {r['earliest_read']} | {r['read']} | {r['consequence']} |"
        )
    return "\n".join(out)


def table_provenance():
    out = ["| Date | Record | What it establishes |", "|---|---|---|"]
    for r in facts["provenance"]:
        url = L.get(r["url"]) if r["url"] else None
        label = f"[{r['surface']}]({url})" if url else r["surface"]
        out.append(f"| {r['date']} | {label}, {r['detail']} | {r['establishes']} |")
    out.append(
        f"| {D['date_utc']} | this designation, [{D['repo']}]({L['aevcoin_repo']}) | the canonical "
        f"{C['name']} {D['version']} identity and the WaterChain definition |"
    )
    out.append(
        f"| {D['revised_utc']} | cross-link to [cultural-structural-resonance]({L['csr_repo']}), "
        f"commit `{CSR_REC['commit'][:7]}` | the `.aevGR` format record section 10 cites, read "
        f"{CSR_REC['read']} |"
    )
    return "\n".join(out)


def table_reference():
    rc = facts["reference_config"]
    out = [
        f"Reference configuration as published in `{rc['repo']}`, `{rc['path']}` "
        f"({rc['lines']}):",
        "",
        "| Parameter | Published value | Read |",
        "|---|---|---|",
    ]
    for name, value, where in rc["rows"]:
        out.append(f"| {name} | {value} | {where} |")
    return "\n".join(out)


def ref_value(param):
    """Read one published parameter out of the reference configuration table."""
    for name, value, _where in facts["reference_config"]["rows"]:
        if name == param:
            return value
    raise SystemExit(f"reference configuration has no parameter {param!r}")


def table_reputation():
    out = [
        "| Class | Coherence on the 0-1 scale | Standing | Band in the published selector |",
        "|---|---|---|---|",
    ]
    for r in facts["reputation_classes"]:
        out.append(f"| {r['class']} | {r['range']} | {r['standing']} | {r['band']} |")
    return "\n".join(out)


def table_references():
    """The reference list, grouped, with every label carried by facts rather than typed here."""
    out, group = [], None
    for r in facts["references"]:
        if r["group"] != group:
            group = r["group"]
            out.append("")
            out.append(group + ":")
        url = L.get(r["url"])
        if url is None:
            raise SystemExit(f"reference {r['label']!r} names no link key {r['url']!r}")
        out.append(f"- [{r['label']}]({url})")
    return "\n".join(out).lstrip()


def table_status():
    out = ["| Claim | Verdict | Evidence read |", "|---|---|---|"]
    for r in facts["implemented"]:
        out.append(f"| {r['claim']} | {r['verdict']} | {r['evidence']} |")
    return "\n".join(out)


def table_superseded():
    out = [
        "| Reference | Stated in | Date of that statement | Supply | Decimals | Consensus name "
        f"| Standing after {D['date_utc']} |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in facts["superseded"]:
        out.append(
            f"| {r['id']} | {r['surface']} | {r['public_date']} | {r['supply']} | "
            f"{r['decimals']} | {r['consensus']} | {r['status']} |"
        )
    return "\n".join(out)


def sup(prefix):
    """One superseded row, selected by its stable identifier prefix."""
    hits = [r for r in facts["superseded"] if r["id"].startswith(prefix)]
    if len(hits) != 1:
        raise SystemExit(f"superseded prefix {prefix!r} selects {len(hits)} rows")
    return hits[0]


AE = facts["auf_economy"]
FW = facts["framework"]
WEB4_SUP = sup("WEB4")
REWARDS_SUP = sup("REWARDS")
AUF_SUP = sup("AUF-ECOLOGY")
AVC_SUP = sup("DRAFT-AVC")

def class_of(score):
    """Which reputation class a 0-1 coherence score falls into, read from facts."""
    hits = []
    for r in facts["reputation_classes"]:
        rng = r["range"]
        if rng.startswith("below"):
            lo, hi = 0.0, float(rng.split()[1])
        else:
            lo, hi = (float(x) for x in rng.split("-"))
        if lo <= score < hi or (hi >= 1.0 and score >= lo):
            hits.append(r["class"])
    if len(hits) != 1:
        raise SystemExit(f"score {score} falls in {len(hits)} reputation classes")
    return hits[0]


CONSENSUS_OLD_FULL = WEB4_SUP["consensus"]
CONSENSUS_OLD = CONSENSUS_OLD_FULL.split(" (")[0]
CONSENSUS_OLD_ABBR = (CONSENSUS_OLD_FULL.split("(")[1].rstrip(")")
                      if "(" in CONSENSUS_OLD_FULL else CONSENSUS_OLD[:3].upper())
REPO_MIN = float(ref_value("Minimum reputation"))
REPO_MIN_01 = REPO_MIN / 100.0
FLOOR_CLASS = class_of(REPO_MIN_01)


def article(value):
    """The article a rendered sentence takes before an interpolated value.

    A numeral is read by its first spoken digit, a word by its first letter, and an initialism by the name of
    its first letter, which is why ML-DSA-65 takes "an" while BIP-340 and 256 take "a". Writing the article in
    the template instead fixes it to whichever constant was in facts.json when the sentence was typed.
    """
    s = str(value).replace(",", "")
    head = re.split(r"[-\s]", s)[0]
    if head.isdigit():
        return "an" if head in ("8", "11", "18") or (len(head) > 1 and head[0] == "8") else "a"
    if head.isupper() and len(head) > 1:
        return "an" if head[0] in "FHLMNRSX" else "a"
    return "an" if head[:1].lower() in "aeiou" else "a"


SCALARS = {
    "TITLE": D["title"],
    "AUTHOR": D["author"],
    "ORCID": D["orcid"],
    "HOLDER": D["holder"],
    "DATE": D["date_utc"],
    "REVISED": D["revised_utc"],
    "VERSION": D["version"],
    "LICENSE": D["license"],
    "CAP_AEV": n(C["cap_aev"]),
    "DECIMALS": n(C["decimals"]),
    "BLOCK_SECONDS": str(C["block_seconds"]),
    "EPOCH_BLOCKS": n(C["epoch_blocks"]),
    "EPOCH_POOL_AEV": n(C["epoch_pool_aev"]),
    "HALVING_EPOCHS": str(C["halving_epochs"]),
    "EPOCH_SECONDS": n(V["epoch_seconds"]),
    "EPOCH_DAYS": f"{V['epoch_days']:.0f}",
    "HALVING_DAYS": n(int(V["halving_days"])),
    "HALVING_YEARS": f"{V['halving_years']:.2f}",
    "PERIOD0_AEV": n(int(V["period0"])),
    "SERIES_SUM_AEV": n(int(V["series"])),
    "CAP_CHECK": CAP_CHECK,
    "WRONG_YEARS": f"{V['wrong_years']:,.1f}",
    "EXHAUST_EPOCHS": n(int(V["exhaust_epochs"])),
    "EXHAUST_YEARS": f"{V['exhaust_years']:.2f}",
    "WRONG_MULT": n(int(V["wrong_mult"])),
    "WRONG_HV": n(V["wrong_hv"]),
    "ALT_PER_BLOCK": n(V["alt_per_block"]),
    "BLOCK_READER_EPOCHS": f"{V['block_reader_epochs']:.2f}",
    "BLOCK_READER_POOL_AEV": n(int(V["block_reader_pool"])),
    "BLOCK_READER_DAYS": f"{V['block_reader_days']:.1f}",
    "DIVISION_LINE": DIVISION_LINE,
    "DUST_LINE": DUST_LINE,
    "ODU_COORDINATES": str(C["odu_coordinates"]),
    "A_ODU_COORD": article(C["odu_coordinates"]),
    "ODU_MAJOR": str(C["odu_major_figures"]),
    "ODU_COMPOUND": str(C["odu_compound_figures"]),
    "BTC_CRITIQUE": facts["btc"]["critique"],
    "FLOOR_NAME": F["name_and_ticker"],
    "FLOOR_COMMIT": F["name_commit"],
    "FLOOR_BRAND": F["brand_archive"],
    "FLOOR_CONSENSUS": F["consensus_code"],
    "FLOOR_RENAME": F["waterchain_rename"],
    "RESONANT_ECONOMY_FILE": AE["anchor_file"],
    "RESONANT_ECONOMY_LINES": AE["anchor_lines"],
    "RESONANT_ECONOMY_SEC": f"{AE['anchor_file']} lines {AE['anchor_lines']}",
    "MINT_FORMULA": AE["mint_formula"],
    "MINT_CONDITIONS": "; ".join(AE["mint_conditions"]),
    "MINT_COUNT": str(len(AE["mint_conditions"])),
    "BURN_CONDITIONS": "; ".join(AE["burn_conditions"]) + ".",
    "BURN_COUNT": str(len(AE["burn_conditions"])),
    "WEB4_FILE": W4["file"],
    "WEB4_SECTION": W4["section"],
    "WEB4_COMMIT": W4["first_commit"].split("T")[0],
    "WEB4_SHAPE": W4["shape"],
    "WEB4_BLOCK_SECONDS": str(W4["block_seconds"]),
    "WEB4_FINALITY": str(W4["finality_blocks"]),
    "SEL_PATH": SEL["path"],
    "SEL_DATE": SEL["first_commit"].split("T")[0],
    "SEL_FLOOR": str(SEL["floor"]),
    "SEL_CEILING": str(SEL["ceiling"]),
    "SEL_ANCHOR": SEL["select_anchor"],
    "REPO_MIN_REPUTATION": ref_value("Minimum reputation"),
    "BAND_COUNT": str(len([r for r in facts["reference_config"]["rows"]
                           if r[0].startswith("Reputation band")])),
    "CLASS_COUNT": str(len(facts["reputation_classes"])),
    "NAME": C["name"],
    "SYMBOL": C["symbol"],
    "CONSENSUS": C["consensus"],
    "REPO_BAND_TOP": ref_value("Reputation band 80-100"),
    "REPO_BAND_MID": ref_value("Reputation band 40-79"),
    "REPO_BAND_LOW": ref_value("Reputation band 0-39"),
    "CONSENSUS_OLD": CONSENSUS_OLD,
    "CONSENSUS_OLD_ABBR": CONSENSUS_OLD_ABBR,
    "CONSENSUS_SHORT": C["consensus_short"],
    "REPO_MIN_01": f"{REPO_MIN_01:.2f}",
    "FLOOR_CLASS": FLOOR_CLASS,
    "A_FLOOR_CLASS": article(FLOOR_CLASS),
    "CONSENSUS_AUF": AUF_SUP["consensus"],
    "NAMING_COUNT": str(len({C["consensus"], WEB4_SUP["consensus"], AUF_SUP["consensus"]})),
    "SUPERSEDED_COUNT": str(len(facts["superseded"])),
    "BTC_DIFF_COUNT": str(len(facts["btc"]["different"])),
    "PLANES": str(FW["planes"]),
    "SEC_COUNT": str(FW["sentience_conditions"]),
    "N2": "N\u00b2",
    "WAVE_LOW": str(FW["wave_low"]),
    "WAVE_HIGH": str(FW["wave_high"]),
    "RESONANCE_AGE": f"{FW['resonance_age_from']} to {FW['resonance_age_to']}",
    "CSR_TIER1": n(CSR["tier1_seeds"]),
    "CSR_CHANNELS": n(CSR_CHANNELS),
    "CSR_ANCHOR": CSR["anchor"],
    "CSR_LANGS": n(LANGS_USED),
    "CSR_TIERS": str(CSR["tier_count"]),
    "CSR_REC_COMMIT": CSR_REC["commit"],
    "CSR_REC_READ": CSR_REC["read"],
    "CSR_REC_FILES": str(CSR_REC["files"]),
    "CSR_REC_SECTIONS": str(CSR_REC["sections"]),
    "CSR_REC_SPECIFIED": str(CSR_REC["sections_specified"]),
    "CSR_REC_THEORETICAL": str(CSR_REC["sections_theoretical"]),
    "OPENSI": OS["platform"],
    "OPENSI_ROLE": OS["role"],
    "OPENSI_REPO": OS["repo"],
    "OPENSI_SPACE": OS["space"],
    "OPENSI_DATE": long_date(OS["date_utc"]),
    "OPENSI_REC_PATH": OS_REC["path"],
    "OPENSI_REC_COMMIT": OS_REC["commit"],
    "OPENSI_REC_COMMIT_SHORT": OS_REC["commit"][:7],
    "OPENSI_REC_BYTES": n(OS_REC["bytes"]),
    "OPENSI_REC_SHA": OS_REC["digest"],
    "OPENSI_LABELS": n(OS["labels_read"]),
    "OPENSI_RELATION": OS["relation"],
    "OPENSI_BOUNDARY_STATUS": BOUNDARIES[0],
    "OPENSI_BOUNDARY_LABELS": BOUNDARIES[1],
    "OPENSI_BOUNDARY_RHYTHM": BOUNDARIES[2],
    "SIG_A": C["sig_a"],
    "SIG_B": C["sig_b"],
    "A_SIG_B": article(C["sig_b"]),
    "RENAME_DATE": F["waterchain_rename"].split("T")[0],
    "REWARDS_DATE": REWARDS_SUP["public_date"],
}

TABLES = {
    "canonical": table_canonical,
    "canonical_preamble": lambda: CANONICAL_PREAMBLE,
    "emission": table_emission,
    "btc": table_btc,
    "collisions": table_collisions,
    "status": table_status,
    "reference": table_reference,
    "reputation": table_reputation,
    "superseded": table_superseded,
    "references": table_references,
    "provenance": table_provenance,
}


def render(text):
    def repl_tab(m):
        key = m.group(1)
        if key not in TABLES:
            raise SystemExit(f"unknown table token: {key}")
        return TABLES[key]().strip("\n")

    def repl_scalar(m):
        key = m.group(1)
        if key not in SCALARS:
            raise SystemExit(f"unknown scalar token: {key}")
        return str(SCALARS[key])

    def repl_link(m):
        key = m.group(1)
        if key not in L:
            raise SystemExit(f"unknown link token: {key}")
        return L[key]

    text = re.sub(r"\{\{T:([a-z_]+)\}\}", repl_tab, text)
    text = re.sub(r"\{\{L:([a-z0-9_]+)\}\}", repl_link, text)
    text = re.sub(r"\{\{([A-Z0-9_]+)\}\}", repl_scalar, text)
    leftover = re.search(r"\{\{[A-Za-z0-9_:]+\}\}", text)
    if leftover:
        raise SystemExit(f"unresolved token {leftover.group(0)}")
    return text


def figure_svg():
    rows = [
        ("Quantum layer", "senton lattice · SEC lock · coherence measured", "#22d3ee"),
        ("Credential layer", "AevCoin (AEV) · " + n(C["cap_aev"]) + " cap · " + str(C["decimals"]) + " decimals", "#fbbf24"),
        ("Record layer", "WaterChain · " + C["consensus"] + " · " + n(C["epoch_blocks"]) + "-block epochs", "#a855f7"),
        ("Address layer", "Odù Seed · " + str(C["odu_coordinates"]) + " coordinates · one per block hash", "#22c55e"),
        ("Settlement layer", "Web3 custody · Web4 .q / HTTQ routing", "#94a3b8"),
    ]
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 470" font-family="DM Mono, ui-monospace, monospace">',
        '<rect width="900" height="470" fill="#020617"/>',
        f'<text x="34" y="46" fill="#e2e8f0" font-size="20">AevCoin on WaterChain, layer map</text>',
        f'<text x="34" y="70" fill="#64748b" font-size="12">designated {D["date_utc"]} · version {D["version"]} · {D["author"]}</text>',
    ]
    y = 100
    for name, detail, colour in rows:
        parts.append(f'<rect x="34" y="{y}" width="832" height="52" rx="6" fill="#0b1220" stroke="{colour}" stroke-width="1.4"/>')
        parts.append(f'<text x="52" y="{y+24}" fill="{colour}" font-size="14">{name}</text>')
        parts.append(f'<text x="52" y="{y+42}" fill="#94a3b8" font-size="12">{detail}</text>')
        if y > 100:
            parts.append(f'<line x1="450" y1="{y-14}" x2="450" y2="{y}" stroke="#1e293b" stroke-width="1.2"/>')
        y += 66
    parts.append("</svg>")
    return "\n".join(parts)


def readme():
    paper_text = open(os.path.join(SRC, "paper.md"), encoding="utf-8").read()
    sections = len(re.findall(r"(?m)^## ", paper_text))
    return "\n".join([
        f"# {C['name']} on WaterChain",
        "",
        f"The designated record layer and credential of the Afolabi Unified Framework. "
        f"Designated {D['date_utc']}, version {D['version']}, revised {D['revised_utc']}, "
        f"by {D['author']} "
        f"(ORCID [{D['orcid']}]({L['orcid']})), {D['holder']}, {D['license']}.",
        "",
        "## The canonical identity",
        "",
        table_canonical(),
        "",
        "In one sentence: WaterChain is the record in which a coherence contribution is "
        "timestamped, an Odù Seed is the address that record carries, and "
        f"{C['name']} ({C['symbol']}) is the credential denominated in that contribution.",
        "",
        "## Contents",
        "",
        "| Path | What it is |",
        "|---|---|",
        "| [paper/aevcoin-waterchain.md](paper/aevcoin-waterchain.md) | the full designated paper, "
        f"{sections} sections |",
        "| [EMISSION.md](EMISSION.md) | the supply schedule and the arithmetic that closes it |",
        "| [SUPERSEDED.md](SUPERSEDED.md) | the "
        f"{len(facts['superseded'])} earlier identities, each dated |",
        "| [figures/layer-map.svg](figures/layer-map.svg) | the layer diagram |",
        "| [CITATION.bib](CITATION.bib) | the citation form for this designation |",
        "| [LICENSE](LICENSE) | the terms for the documents, the generator and the mechanisms |",
        "",
        "## Status",
        "",
        table_status(),
        "",
        "## Relationship to the rest of the estate",
        "",
        "- Platform designation naming the substrate class this record's claims are stated against: "
        f"[{OS['repo']}]({L['opensi_repo']}), whose [{OS_REC['path']}]({L['opensi_designation']}) is "
        f"pinned to commit `{OS_REC['commit']}` at {OS_REC['bytes']:,} bytes with SHA-256 "
        f"`{OS_REC['digest']}`, designated {long_date(OS['date_utc'])}; the same record served as "
        f"pages by [{OS['space']}]({L['opensi_space']}) at "
        f"[the record index]({L['opensi_index']}) and "
        f"[the condition summary]({L['opensi_conditions']}). "
        f"The relation of this record to it: {OS['relation']}. "
        f"{BOUNDARIES[0]} {BOUNDARIES[1]} {BOUNDARIES[2]}",
        f"- Framework spine: [{L['auf_papers'].rsplit('/', 1)[-1]}]({L['auf_papers']}) and "
        f"[afolabi-unified-framework]({L['unified_framework']}).",
        f"- Condition set whose SEC-1 states the 𝕄 the mint rule reads: "
        f"[physics-of-intelligence]({L['physics']}).",
        f"- Language preservation whose archives need this record layer: "
        f"[cultural-structural-resonance]({L['csr_repo']}), which designates the `.aevGR` format, and "
        f"[Cultural Structural Resonance]({L['auf_papers_csr_pdf']}), the paper it specifies against.",
        f"- Name system and transport the credential settles over: "
        f"[quantum-web-standards]({L['quantum_web_standards']}), "
        f"[quantum-internet]({L['quantum_internet']}).",
        f"- Record layer this designation binds transactions to: "
        f"[quantum-lattice-cryptography]({L['quantum_lattice_crypto']}).",
        f"- Philosophy the credential is an instrument of: "
        f"[philosophy-of-intelligence]({L['philosophy']}).",
        "",
        "## What this repository does not contain",
        "",
        "No validator handshake, no network interface, no genesis state, no token sale terms, "
        "no price and no valuation figure. The mechanism behind the routing layer and the Odù "
        "coordinate assignment stays in specifications whose disclosure is a separate decision.",
        "",
        "## Prior art and standing",
        "",
        table_collisions(),
        "",
        f"Earliest dated public use of {C['name']} with the ticker {C['symbol']}: "
        f"{F['name_and_ticker']}. This designation, "
        f"{D['date_utc']}, is the first public statement of the canonical identity, of the "
        f"{str(C['halving_epochs'])}-epoch halving interval, and of the block-hash-as-Odù-Seed "
        "property together.",
        "",
        "License: " + D["license"] + ", stated in [LICENSE](LICENSE).",
        "",
    ])


def emission_doc():
    return "\n".join([
        f"# {C['name']} emission schedule",
        "",
        f"Computed from six constants, designated {D['date_utc']}. Every number here is "
        "produced by `make_repo.py`; none is typed in.",
        "",
        "## Constants",
        "",
        f"- cap: {n(V['cap'])} {C['symbol']} = {n(V['cap_base'])} base units at {C['decimals']} decimals",
        f"- block interval: {C['block_seconds']} seconds",
        f"- epoch: {n(C['epoch_blocks'])} blocks = {n(V['epoch_seconds'])} seconds = {V['epoch_days']:.0f} days",
        f"- first epoch pool: {n(C['epoch_pool_aev'])} {C['symbol']} = {n(V['pool_base'])} base units",
        f"- halving interval: {C['halving_epochs']} epochs = {n(int(V['halving_days']))} days = {V['halving_years']:.2f} years",
        "",
        "## Schedule",
        "",
        table_emission(),
        "",
        f"## Why the interval is {C['halving_epochs']} epochs",
        "",
        CAP_CHECK + ".",
        "",
        f"An interval of {n(V['wrong_hv'])} epochs does not close. It places the first halving at "
        f"{V['wrong_years']:,.1f} years, by which time emission would have issued "
        f"{n(int(V['wrong_mult']))} times the declared cap, and the cap itself would be "
        f"reached at epoch {n(int(V['exhaust_epochs']))}, {V['exhaust_years']:.2f} years from "
        f"genesis. The value {n(V['wrong_hv'])} is the Bitcoin figure in blocks; here it is epochs, so it "
        "must be divided by the blocks in an epoch before it can be used.",
        "",
        f"A per-block reading of the same figure is also closed out: {n(V['alt_per_block'])} " + C['symbol'] +
        f" per block is {n(V['block_reader_pool'])} {C['symbol']} per epoch, which exhausts the "
        f"cap in {V['block_reader_epochs']:.2f} epochs, about {V['block_reader_days']:.1f} days.",
        "",
        "## Distribution inside an epoch",
        "",
        "```",
        DIVISION_LINE,
        DUST_LINE,
        "```",
        "",
        f"Check: {n(V['hi_blocks'])} × {n(V['per_block'] + 1)} + {n(V['lo_blocks'])} × "
        f"{n(V['per_block'])} = {n(V['pool_base'])} base units, which is the epoch pool exactly, "
        "with no remainder and no unassigned units.",
        "",
        "## Recompute it",
        "",
        "The repository carries `src/facts.json`, `src/paper.md`, `make_repo.py` and",
        "`check_repo.py`, so nothing below is taken on trust.",
        "",
        "```sh",
        f"python3 make_repo.py             # writes the {len(PUBLISHED)} published files into out/",
        "python3 check_repo.py            # recomputes every figure, resolves every route, reads every name",
        "python3 check_repo.py --selftest # each cell must name the edit that breaks it",
        "for f in " + " ".join(PUBLISHED) + "; do",
        '    cmp -s "$f" "out/$f" || echo "DRIFT $f"',
        "done",
        "```",
        "",
        "The loop compares the published copies with the bytes the generator writes. It prints",
        "nothing while the two agree.",
        "",
    ])


def superseded_doc():
    return "\n".join([
        "# Superseded identities",
        "",
        f"Designated {D['date_utc']}. Each row is a description this estate published, kept "
        "visible with its own date because the date each was stated is part of the prior-art "
        "record. The canonical identity is in [README.md](README.md).",
        "",
        table_superseded(),
        "",
        "## What changes for a reader of each document",
        "",
        f"- Where an earlier text states a supply of {WEB4_SUP['supply']} at "
        f"{WEB4_SUP['decimals']} decimals, read {n(C['cap_aev'])} at {C['decimals']}.",
        f"- Where an earlier text states {REWARDS_SUP['supply']} at {REWARDS_SUP['decimals']} "
        f"decimals, read a capped supply with the halving schedule in [EMISSION.md](EMISSION.md).",
        f"- Where an earlier text says {WEB4_SUP['consensus']}, read {C['consensus']} for the "
        "same integral under a corrected name.",
        f"- Where an earlier text uses {AVC_SUP['symbol']}, read {C['symbol']}. There is no "
        "second currency.",
        f"- Where an earlier text uses {AUF_SUP['symbol']} as a spelling, read {C['name']}.",
        "",
        "No earlier document is edited in place. This file is the record of the change and its "
        "date.",
        "",
    ])


def citation():
    parts = [
        f"@misc{{afolabi{YEAR}{C['symbol'].lower()},",
        f"  author       = {{{D['author']}}},",
        f"  title        = {{{D['title']}}},",
        f"  year         = {{{YEAR}}},",
        f"  month        = {MONTHS[int(D['date_utc'].split('-')[1])]},",
        f"  note         = {{Designation of the canonical {C['name']} identity, version "
        f"{D['version']}, {D['date_utc']}. Repository {D['repo']}. ORCID {D['orcid']}.}},",
        f"  url          = {{https://github.com/{D['repo']}}}",
        "}",
        "",
    ]
    return "\n".join(parts)


PUBLISHED = ["README.md", "EMISSION.md", "SUPERSEDED.md", "CITATION.bib", "LICENSE",
             "paper/aevcoin-waterchain.md", "figures/layer-map.svg"]


def license_doc():
    COLLIDE = [r["name"] for r in facts["collisions"]]
    """Generated because the repository's claim is that no published prose is typed in."""
    return "\n".join([
        "Licence terms for this repository",
        "",
        f"Copyright (c) {D['date_utc'][:4]} {D['author']} \u00b7 {D['holder']}.",
        f"ORCID {D['orcid']}. Designation {D['date_utc']}, version {D['version']}.",
        "",
        "This repository distinguishes three classes of material: the documents, the generator that",
        "derives them, and the mechanisms they describe. The first two carry a licence, the third",
        "does not. Read each section before reusing anything.",
        "",
        f"1. DOCUMENTS \u2014 {D['license']}",
        "",
        "The prose, tables and diagrams in README.md, EMISSION.md, SUPERSEDED.md, CITATION.bib,",
        "paper/ and figures/ are licensed under the Creative Commons Attribution 4.0 International",
        "licence. The canonical text is at",
        "https://creativecommons.org/licenses/by/4.0/legalcode and the human-readable summary at",
        "https://creativecommons.org/licenses/by/4.0/deed.en",
        "",
        "You may copy, redistribute, adapt and build commercially on these documents on one",
        "condition: attribution. Credit as",
        "",
        f'    {D["author"]}, "{D["title"]}",',
        f"    Aevov / WPWakanda LLC, {D['date_utc'][:4]}. ORCID {D['orcid']}.",
        "",
        "and link to this repository. Where a quotation here is attributed to a third party, that",
        "party's own terms continue to apply to the quoted span.",
        "",
        f"2. GENERATOR AND CHECKS \u2014 {D['license']}",
        "",
        "make_repo.py, check_repo.py and src/ are the record's derivation: they turn the constants",
        "in src/facts.json into every published sentence. They carry the same licence as the",
        "documents, so a reader can rerun them and compare bytes. They are published to make the",
        "figures checkable, not as reference code for a ledger.",
        "",
        "3. MECHANISMS \u2014 NOT LICENSED BY THIS REPOSITORY",
        "",
        "Nothing here grants any right to the executable material the documents describe. That",
        "includes the consensus handshake, the Od\u00f9 coordinate assignment, the routing layer, the",
        "genesis state, the validator selection mechanism behind the ledger, and every",
        "implementation detail of a running WaterChain node.",
        "",
        f"Those are trade secrets of {D['holder']}. They are not published here or",
        "elsewhere in this account, and are available only under a written agreement. Contact:",
        "https://github.com/aevov",
        "",
        "4. PRIOR ART",
        "",
        "The designation, the emission arithmetic, the identity table and the superseded-identity",
        "record in this repository are published as prior art. Publication here is not a grant of",
        "licence and not a waiver of any claim. Any party implementing the credential described in",
        "these documents is asked to cite it.",
        "",
        "5. NO WARRANTY",
        "",
        "The documents are provided as they are, without warranty of any kind, express or implied,",
        "to the extent permitted by applicable law. The statements about other parties' use of",
        "the names " + ", ".join(COLLIDE[:2]) + " and " + COLLIDE[2] + " are this author's reading",
        "of those parties' own published material. They are not claims about undisclosed",
        "internals, and they are not statements about the quality, accuracy or commercial value",
        "of the systems named. This repository states no price, makes no offering, and contains no",
        "projection of value.",
        "",
    ])


WRAP_AT = 96
LINK_RE = re.compile(r"\[[^\]]*\]\([^)\s]*\)")
LIST_RE = re.compile(r"^\s*(?:[-*+] |\d+\. )")
MARK = re.compile("\x00(\\d{3})\x00*")


def wrap_line(line):
    """Refill one prose block at WRAP_AT.

    A markdown link is held as one indivisible chunk: CommonMark refuses a destination carrying
    whitespace, so a wrap inside a label or target silently becomes plain text. The placeholder is
    the same length as the span it hides, so the refill measures the line as the reader will see it
    and only a link longer than WRAP_AT is allowed to overflow.
    """
    marker = re.match(r"^(\s*)(?:([-*+] )|(\d+\. ))?", line)
    indent = marker.group(1) or ""
    bullet = (marker.group(2) or marker.group(3) or "")
    spans = []

    def stash(m):
        spans.append(m.group(0))
        return "\x00" + f"{len(spans) - 1:03d}" + "\x00" * max(0, len(m.group(0)) - 4)

    guarded = LINK_RE.sub(stash, line[len(indent) + len(bullet):])

    def restore(chunk):
        return MARK.sub(lambda m: spans[int(m.group(1))], chunk)

    return "\n".join(restore(c) for c in textwrap.wrap(
        guarded, width=WRAP_AT, initial_indent=indent + bullet,
        subsequent_indent=indent + " " * len(bullet),
        break_long_words=False, break_on_hyphens=False))


def wrap_markdown(text):
    """Refill each paragraph as a block, leaving code, tables and headings alone.

    Per-line refilling is what left the published text with a one-word line and a split link: a
    substitution lengthens one source line and the wrap has nothing to borrow from its neighbours.
    """
    out, para, fence = [], [], False

    def flush():
        if para:
            out.append(wrap_line(" ".join(para)))
            del para[:]

    for line in text.split("\n"):
        if line.strip().startswith("```"):
            flush()
            fence = not fence
            out.append(line)
            continue
        if fence:
            out.append(line)
            continue
        if not line.strip() or line.startswith(("#", "|")):
            flush()
            out.append(line)
            continue
        if LIST_RE.match(line):
            flush()
            out.append(wrap_line(line))
            continue
        para.append(line.strip())
    flush()
    return "\n".join(out)


def write(rel, text):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if rel.endswith(".md"):
        text = wrap_markdown(text)
    data = text.encode("utf-8")
    with open(p, "wb") as fh:
        fh.write(data)
    return rel, len(data), hashlib.sha256(data).hexdigest()


def main():
    if os.path.isdir(OUT):
        for root, _dirs, files in os.walk(OUT):
            for f in files:
                os.remove(os.path.join(root, f))
    paper = render(open(os.path.join(SRC, "paper.md"), encoding="utf-8").read())
    manifest = [write("paper/aevcoin-waterchain.md", paper)]
    manifest.append(write("README.md", readme()))
    manifest.append(write("EMISSION.md", emission_doc()))
    manifest.append(write("SUPERSEDED.md", superseded_doc()))
    manifest.append(write("CITATION.bib", citation()))
    manifest.append(write("LICENSE", license_doc()))
    manifest.append(write("figures/layer-map.svg", figure_svg()))
    built = sorted(rel for rel, _s, _d in manifest)
    if built != sorted(PUBLISHED):
        raise SystemExit(f"the build wrote {built}, the published recipe lists {sorted(PUBLISHED)}")
    for rel, size, digest in sorted(manifest):
        print(f"{rel}\t{size}\t{digest[:16]}")
    if "--check" in sys.argv:
        print(f"derived: epoch={V['epoch_days']:.0f}d halving={V['halving_years']:.2f}y "
              f"series={n(int(V['series']))} cap={n(V['cap'])} perblock={n(V['per_block'])} "
              f"rem={V['rem']}")
        print("closure checks: PASS")


if __name__ == "__main__":
    main()
