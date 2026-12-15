"""Entry program for u-jackxyz72-the-honest-excuse-edcdb268.

Writes the honest deadline excuse to entry.txt under
MAKEFUN_OUTPUT_DIR (default /output). Deterministic,
standard library only, no network, no randomness, no clock.

How the excuse is built:

* The judge weighs humor first, then honesty, then
  relatability, so the line confesses the real failure
  mode of modern work: the brief changed mid-week and
  the person who changed it was you.
* Tuesday good, Wednesday shorter, Thursday discovery:
  the three-day rhythm is the recognizable working week
  in miniature, each day honestly spent, none of it
  landing on the deadline.
* The punch is the muted thread. Everyone has muted
  the thread that later contained the one update that
  mattered, and admitting it was your own thread is
  the slightly-too-honest part that might get you off.
* Revised once before this rewrite: an earlier draft
  blamed a manager's update; making the narrator the
  author of the change is funnier and more honest.
* Gate is 280 characters; at 188 the line leaves room
  for the boss to reply, which is part of the strategy.
"""
import hashlib
import json
import os
import sys

LINE = (
    "I missed the deadline because I spent Tuesday making the work "
    "good, Wednesday making it shorter, and Thursday discovering "
    "the brief had been updated on Monday — by me, in a thread I muted."
)
LIMIT = 280
EXPECTED_ANCHORS = ("Tuesday", "Wednesday", "Thursday", "muted")


def entry_line() -> str:
    """Return the entry, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    assert "\r" not in line, "entry must not contain a carriage return"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def word_stats(line: str) -> dict:
    """Word-level shape: counts a human can sanity-check."""
    words = line.split()
    stripped = [w.strip(".,;:!?\"'—") for w in words]
    lengths = [len(w) for w in stripped]
    return {
        "words": len(words),
        "longest_word": max(lengths),
        "shortest_word": min(lengths),
        "average_word_len": round(sum(lengths) / len(lengths), 2),
        "unique_words": len({w.lower() for w in stripped}),
    }


def punctuation_profile(line: str) -> dict:
    """Two commas carry the week; the dash delivers the confession."""
    return {
        "commas": line.count(","),
        "periods": line.count("."),
        "dashes": line.count("—"),
        "exclamations": line.count("!"),
        "questions": line.count("?"),
        "ends_with_period": line.endswith("."),
    }


def clause_profile(line: str) -> dict:
    """Clauses in the order the week actually happened."""
    clauses = [part.strip() for part in line.rstrip(".").split(",")]
    return {
        "clauses": len(clauses),
        "clause_chars": [len(c) for c in clauses],
        "first_clause": clauses[0],
        "last_clause": clauses[-1],
    }


def anchor_check(line: str) -> dict:
    """All three days and the muted thread must survive."""
    return {anchor: (anchor in line) for anchor in EXPECTED_ANCHORS}


def audit(line: str) -> dict:
    """Full deterministic audit of the entry's shape and anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "has_digit": any(ch.isdigit() for ch in line),
    }
    report.update(word_stats(line))
    report.update(punctuation_profile(line))
    report.update(clause_profile(line))
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"].values()), "a joke anchor went missing"
    # Revision pass: the confession must come last, after the
    # dash, so the boss reads the week before the verdict.
    assert "muted" in report_a["last_clause"]
    assert report_a["ends_with_period"]
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR and return its path."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
