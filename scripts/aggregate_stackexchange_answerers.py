"""Aggregate a Stack Exchange site's answerers into daily risk-set tables.

    python scripts/aggregate_stackexchange_answerers.py --print-url
    python scripts/aggregate_stackexchange_answerers.py --check-archive <7z> --inventory <json>
    python scripts/aggregate_stackexchange_answerers.py --posts Posts.xml --votes Votes.xml \
        --output-dir <built> [--compare datasets/<id>/derived]

The input is one site of the Stack Exchange data dump (CC BY-SA, various
versions), from the community re-upload of the 2025-12-31 release on the
Internet Archive. The site archive is pinned by size, MD5, SHA-1 (from the
Internet Archive) and SHA-256 (recorded by the first run), and is not stored
here. Only Posts.xml and Votes.xml are read.

An answerer is a user with at least one answer. For each answerer the script
derives, in memory only: the day of the first answer (time zero), the day of
the last answer, and the first day on which an answer of theirs was accepted
by the asker (a vote of type 1 on the answer, when the asker is someone else).
Follow-up ends on END (one year before the dump ends): an answerer whose last
answer is on or before END stopped answering on that day, and the dump shows
at least a year without an answer after it. Answerers still answering after
END are censored at END.

No row per user is written. The outputs are counts: for every day since the
first answer, the number of answerers at risk and the number who stopped,
split by the year of the first answer and by acceptance status, which are the
sufficient statistics of a Cox model with one binary covariate. Acceptance
status is given two ways: as a time-varying covariate (accepted before that
day) and as the naive fixed classification (ever accepted by END). Landmark
tables classify answerers still answering at 7, 30, 90 and 365 days by
acceptance before the landmark. Cohort summaries and monthly activity counts
complete the set. The script uses only the standard library.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from collections.abc import Iterator, Mapping, Sequence
from datetime import date
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

VERSION = "1.0 (2026-12-14)"
SITE = "stats.stackexchange.com"
ITEM = "stackexchange_20251231"
URL = f"https://archive.org/download/{ITEM}/{ITEM}/{SITE}.7z"
DUMP_END = date(2025, 12, 31)
END = date(2024, 12, 31)
LANDMARKS = (7, 30, 90, 365)
LANDMARK_HORIZON = 1826  # days after the landmark, five years
ANSWER, QUESTION = "2", "1"
ACCEPTED = "1"
UP = "2"
CHUNK = 1 << 20
OUTPUTS = (
    "risk_sets_time_varying.csv",
    "risk_sets_ever_accepted.csv",
    "risk_sets_landmark.csv",
    "cohorts.csv",
    "monthly_activity.csv",
    "answerers_profile.json",
)


class PinError(RuntimeError):
    """The archive does not match its pin."""


def digests(path: Path) -> dict[str, Any]:
    md5, sha1, sha256 = hashlib.md5(), hashlib.sha1(), hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        while block := handle.read(CHUNK):
            md5.update(block)
            sha1.update(block)
            sha256.update(block)
            size += len(block)
    return {"bytes": size, "md5": md5.hexdigest(), "sha1": sha1.hexdigest(), "sha256": sha256.hexdigest()}


def check_archive(path: Path, inventory: Mapping[str, Any]) -> dict[str, Any]:
    """Check the archive against every digest the inventory pins; return what was observed."""
    observed = digests(path)
    for key in ("bytes", "md5", "sha1", "sha256"):
        pinned = inventory.get(key)
        if pinned is not None and pinned != observed[key]:
            raise PinError(f"{path.name}: {key} {observed[key]}, pinned {pinned}")
    return observed


def rows(path: Path) -> Iterator[dict[str, str]]:
    """Attributes of every <row> element, streamed."""
    for _, element in ElementTree.iterparse(path, events=("end",)):
        if element.tag == "row":
            yield dict(element.attrib)
            element.clear()


def day(stamp: str) -> date:
    return date.fromisoformat(stamp[:10])


class Answerers:
    """Per-user dates kept in memory while the counts are built."""

    def __init__(self) -> None:
        self.first: dict[int, date] = {}
        self.last: dict[int, date] = {}
        self.answers: Counter[int] = Counter()
        self.accepted_first: dict[int, date] = {}
        self.answer_owner: dict[int, int] = {}
        self.question_owner: dict[int, int] = {}
        self.answer_parent: dict[int, int] = {}
        self.skipped: Counter[str] = Counter()
        self.monthly: dict[str, Counter[str]] = defaultdict(Counter)
        self.self_accepted = 0
        self.acceptances = 0
        self.last_activity_day: date = date.min

    def read_posts(self, path: Path) -> None:
        for row in rows(path):
            kind = row.get("PostTypeId")
            if kind not in (ANSWER, QUESTION):
                continue
            created = day(row["CreationDate"])
            self.last_activity_day = max(self.last_activity_day, created)
            owner = row.get("OwnerUserId")
            month = created.isoformat()[:7]
            if kind == QUESTION:
                self.monthly[month]["questions"] += 1
                if owner:
                    self.question_owner[int(row["Id"])] = int(owner)
                continue
            self.monthly[month]["answers"] += 1
            if not owner or int(owner) <= 0:
                self.skipped["answer_without_owner"] += 1
                continue
            user = int(owner)
            post = int(row["Id"])
            self.answer_owner[post] = user
            self.answer_parent[post] = int(row.get("ParentId") or 0)
            self.answers[user] += 1
            if user not in self.first or created < self.first[user]:
                self.first[user] = created
            if user not in self.last or created > self.last[user]:
                self.last[user] = created

    def read_votes(self, path: Path) -> None:
        for row in rows(path):
            if row.get("VoteTypeId") != ACCEPTED:
                continue
            post = int(row["PostId"])
            user = self.answer_owner.get(post)
            if user is None:
                self.skipped["acceptance_not_on_owned_answer"] += 1
                continue
            when = day(row["CreationDate"])
            self.acceptances += 1
            self.monthly[when.isoformat()[:7]]["acceptances"] += 1
            if self.question_owner.get(self.answer_parent[post]) == user:
                self.self_accepted += 1
                continue
            if user not in self.accepted_first or when < self.accepted_first[user]:
                self.accepted_first[user] = when

    def new_answerers_by_month(self) -> Counter[str]:
        return Counter(first.isoformat()[:7] for first in self.first.values())


def add_interval(table: dict[tuple[Any, ...], list[int]], key: tuple[Any, ...], start: int, end: int, size: int) -> None:
    """Add one answerer at risk on days start..end (inclusive) of a difference array."""
    row = table.setdefault(key, [0] * (size + 2))
    row[start] += 1
    row[end + 1] -= 1


def risk_rows(
    at_risk: Mapping[tuple[Any, ...], list[int]], events: Mapping[tuple[Any, ...], Counter[int]], size: int
) -> Iterator[tuple[tuple[Any, ...], int, int, int]]:
    for key in sorted(at_risk):
        running = 0
        diffs = at_risk[key]
        for t in range(1, size + 1):
            running += diffs[t]
            if running:
                yield key, t, running, events.get(key, Counter())[t]


def build(posts: Path, votes: Path, output_dir: Path) -> dict[str, Any]:
    data = Answerers()
    data.read_posts(posts)
    data.read_votes(votes)
    if data.last_activity_day < DUMP_END.replace(month=12, day=1):
        raise ValueError(f"last post on {data.last_activity_day}, expected data up to {DUMP_END}")

    size = (END - min(data.first.values())).days + 1
    tv_risk: dict[tuple[Any, ...], list[int]] = {}
    tv_events: dict[tuple[Any, ...], Counter[int]] = defaultdict(Counter)
    ever_risk: dict[tuple[Any, ...], list[int]] = {}
    ever_events: dict[tuple[Any, ...], Counter[int]] = defaultdict(Counter)
    lm_risk: dict[tuple[Any, ...], list[int]] = {}
    lm_events: dict[tuple[Any, ...], Counter[int]] = defaultdict(Counter)
    cohorts: dict[int, Counter[str]] = defaultdict(Counter)
    answers_hist: Counter[str] = Counter()

    for user, first in data.first.items():
        if first > END:
            continue
        last = data.last[user]
        cohort = first.year
        stopped = last <= END
        exit_ = ((last if stopped else END) - first).days + 1
        accepted = data.accepted_first.get(user)
        exposure = (accepted - first).days + 1 if accepted is not None and accepted <= END else None
        c = cohorts[cohort]
        c["answerers"] += 1
        c["stopped"] += stopped
        c["single_answer"] += data.answers[user] == 1
        c["answers"] += data.answers[user]
        c["person_days"] += exit_
        answers_hist[bucket(data.answers[user])] += 1

        # Time-varying: unexposed until the day of the first acceptance, exposed after it.
        if exposure is None or exposure >= exit_:
            add_interval(tv_risk, (cohort, 0), 1, exit_, size)
            if stopped:
                tv_events[(cohort, 0)][exit_] += 1
        else:
            add_interval(tv_risk, (cohort, 0), 1, exposure, size)
            add_interval(tv_risk, (cohort, 1), exposure + 1, exit_, size)
            if stopped:
                tv_events[(cohort, 1)][exit_] += 1
            c["accepted_before_stopping"] += 1

        # Naive: classified once and for all by an acceptance at any time up to END.
        ever = int(exposure is not None)
        add_interval(ever_risk, (cohort, ever), 1, exit_, size)
        if stopped:
            ever_events[(cohort, ever)][exit_] += 1
        if ever:
            c["ever_accepted"] += 1
            c["immortal_days"] += min(exposure, exit_)
            c["accepted_after_stopping"] += exposure >= exit_

        for landmark in LANDMARKS:
            if exit_ <= landmark:
                continue
            group = int(exposure is not None and exposure <= landmark)
            remaining = exit_ - landmark
            horizon = min(remaining, LANDMARK_HORIZON)
            add_interval(lm_risk, (landmark, group), 1, horizon, LANDMARK_HORIZON)
            if stopped and remaining <= LANDMARK_HORIZON:
                lm_events[(landmark, group)][remaining] += 1
            c[f"at_landmark_{landmark}"] += 1

    output_dir.mkdir(parents=True, exist_ok=True)
    counts: dict[str, int] = {}
    counts["risk_sets_time_varying.csv"] = write(
        output_dir / "risk_sets_time_varying.csv",
        ("cohort", "day", "accepted", "at_risk", "stopped"),
        ((k[0], t, k[1], n, d) for k, t, n, d in risk_rows(tv_risk, tv_events, size)),
    )
    counts["risk_sets_ever_accepted.csv"] = write(
        output_dir / "risk_sets_ever_accepted.csv",
        ("cohort", "day", "ever_accepted", "at_risk", "stopped"),
        ((k[0], t, k[1], n, d) for k, t, n, d in risk_rows(ever_risk, ever_events, size)),
    )
    counts["risk_sets_landmark.csv"] = write(
        output_dir / "risk_sets_landmark.csv",
        ("landmark", "days_after", "accepted_by_landmark", "at_risk", "stopped"),
        ((k[0], t, k[1], n, d) for k, t, n, d in risk_rows(lm_risk, lm_events, LANDMARK_HORIZON)),
    )
    fields = (
        "cohort", "answerers", "stopped", "single_answer", "answers", "person_days", "ever_accepted",
        "accepted_before_stopping", "accepted_after_stopping", "immortal_days",
        *(f"at_landmark_{lm}" for lm in LANDMARKS),
    )
    counts["cohorts.csv"] = write(
        output_dir / "cohorts.csv",
        fields,
        ((year, *(cohorts[year][f] for f in fields[1:])) for year in sorted(cohorts)),
    )
    new = data.new_answerers_by_month()
    months = sorted(set(data.monthly) | set(new))
    counts["monthly_activity.csv"] = write(
        output_dir / "monthly_activity.csv",
        ("month", "questions", "answers", "acceptances", "new_answerers"),
        ((m, data.monthly[m]["questions"], data.monthly[m]["answers"], data.monthly[m]["acceptances"], new[m])
         for m in months),
    )
    totals = Counter()
    for c in cohorts.values():
        totals.update(c)
    profile = {
        "script": "scripts/aggregate_stackexchange_answerers.py",
        "version": VERSION,
        "site": SITE,
        "dump": ITEM,
        "dump_end": DUMP_END.isoformat(),
        "follow_up_end": END.isoformat(),
        "landmarks": list(LANDMARKS),
        "landmark_horizon_days": LANDMARK_HORIZON,
        "last_post_day": data.last_activity_day.isoformat(),
        "answerers_in_dump": len(data.first),
        "answerers_followed": totals["answerers"],
        "totals": dict(sorted(totals.items())),
        "acceptances": data.acceptances,
        "self_accepted": data.self_accepted,
        "skipped": dict(sorted(data.skipped.items())),
        "answers_per_answerer": dict(sorted(answers_hist.items(), key=lambda kv: BUCKETS.index(kv[0]))),
        "files": counts,
    }
    write_json(output_dir / "answerers_profile.json", profile)
    return profile


BUCKETS = ("1", "2", "3-4", "5-9", "10-19", "20-49", "50-99", "100+")


def bucket(n: int) -> str:
    for limit, name in ((1, "1"), (2, "2"), (4, "3-4"), (9, "5-9"), (19, "10-19"), (49, "20-49"), (99, "50-99")):
        if n <= limit:
            return name
    return "100+"


def write(path: Path, header: Sequence[str], body: Iterator[Sequence[Any]]) -> int:
    count = 0
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        for row in body:
            writer.writerow(row)
            count += 1
    return count


def write_json(path: Path, document: Any) -> None:
    path.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def compare(built: Path, stored: Path) -> list[str]:
    differ = []
    for name in OUTPUTS:
        a, b = built / name, stored / name
        if not a.exists() or not b.exists() or a.read_bytes() != b.read_bytes():
            differ.append(name)
    return differ


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--print-url", action="store_true")
    action.add_argument("--check-archive", type=Path, metavar="ARCHIVE")
    action.add_argument("--posts", type=Path)
    parser.add_argument("--votes", type=Path)
    parser.add_argument("--inventory", type=Path)
    parser.add_argument("--observed", type=Path, help="write the observed digests here")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args(argv)

    if args.print_url:
        print(URL)
        return 0
    if args.check_archive:
        inventory = json.loads(args.inventory.read_text(encoding="utf-8")) if args.inventory else {}
        observed = check_archive(args.check_archive, inventory)
        missing = [k for k in ("bytes", "md5", "sha1", "sha256") if inventory.get(k) is None]
        print(f"{args.check_archive.name}: {observed}; not pinned yet: {missing or 'none'}")
        if args.observed:
            write_json(args.observed, {"name": f"{SITE}.7z", "url": URL, **observed})
        return 0
    if args.votes is None or args.output_dir is None:
        parser.error("--posts needs --votes and --output-dir")
    profile = build(args.posts, args.votes, args.output_dir)
    print(json.dumps({k: profile[k] for k in ("answerers_followed", "totals", "files")}, sort_keys=True))
    if args.compare is not None:
        if not args.compare.exists():
            print(f"no stored files at {args.compare}; nothing compared")
            return 0
        differ = compare(args.output_dir, args.compare)
        if differ:
            print("differ from the stored files: " + ", ".join(differ), file=sys.stderr)
            return 1
        print(f"identical to {args.compare}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
