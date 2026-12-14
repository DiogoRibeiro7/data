"""Offline tests of the Stack Exchange answerer aggregation on a synthetic site.

The real archive (632 MB) is not stored here; the workflow
build-stackexchange-answerers.yml checks it and the stored files.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import aggregate_stackexchange_answerers as se


def post(i: int, kind: str, when: str, owner: int | None, parent: int | None = None) -> str:
    attrs = f'Id="{i}" PostTypeId="{kind}" CreationDate="{when}T10:00:00.000"'
    if owner is not None:
        attrs += f' OwnerUserId="{owner}"'
    if parent is not None:
        attrs += f' ParentId="{parent}"'
    return f"  <row {attrs} Body=\"&lt;p&gt;text, with a comma&lt;/p&gt;\" />"


def vote(i: int, post_id: int, kind: str, when: str) -> str:
    return f'  <row Id="{i}" PostId="{post_id}" VoteTypeId="{kind}" CreationDate="{when}T00:00:00.000" />'


class AnswerersTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        posts = [
            post(1, "1", "2020-01-01", 9),
            # User 1: answers on day 1 and day 11, accepted on day 6, still answering after END.
            post(2, "2", "2020-01-01", 1, 1),
            post(3, "2", "2020-01-11", 1, 1),
            post(4, "2", "2025-03-01", 1, 1),
            # User 2: one answer, accepted three days later, after their last answer.
            post(5, "2", "2021-06-01", 2, 1),
            # User 3: two answers, never accepted, stops on day 31.
            post(6, "2", "2021-01-01", 3, 1),
            post(7, "2", "2021-01-31", 3, 1),
            # User 4: answers their own question, self-accepted, stops on day 101.
            post(8, "1", "2022-01-01", 4),
            post(9, "2", "2022-01-01", 4, 8),
            post(10, "2", "2022-04-11", 4, 8),
            # Deleted owner and a user whose first answer is after END.
            post(11, "2", "2023-01-01", None, 1),
            post(12, "2", "2025-06-01", 5, 1),
            post(13, "1", "2025-12-20", 9),
        ]
        votes = [
            vote(1, 2, "1", "2020-01-06"),
            vote(2, 2, "2", "2020-01-02"),
            vote(3, 5, "1", "2021-06-04"),
            vote(4, 9, "1", "2022-01-02"),
            vote(5, 11, "1", "2023-01-02"),
        ]
        self.posts = self.root / "Posts.xml"
        self.votes = self.root / "Votes.xml"
        self.posts.write_text("<?xml version=\"1.0\" encoding=\"utf-8\"?>\n<posts>\n" + "\n".join(posts) + "\n</posts>\n", encoding="utf-8")
        self.votes.write_text("<?xml version=\"1.0\" encoding=\"utf-8\"?>\n<votes>\n" + "\n".join(votes) + "\n</votes>\n", encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def table(self, out: Path, name: str) -> list[dict[str, str]]:
        with (out / name).open(encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))

    def test_cohorts_and_profile(self) -> None:
        out = self.root / "built"
        profile = se.build(self.posts, self.votes, out)
        self.assertEqual(profile["answerers_followed"], 4)
        self.assertEqual(profile["self_accepted"], 1)
        self.assertEqual(profile["skipped"], {"acceptance_not_on_owned_answer": 1, "answer_without_owner": 1})
        cohorts = {int(r["cohort"]): r for r in self.table(out, "cohorts.csv")}
        self.assertEqual(sorted(cohorts), [2020, 2021, 2022])
        c2021 = cohorts[2021]
        self.assertEqual((c2021["answerers"], c2021["stopped"], c2021["ever_accepted"]), ("2", "2", "1"))
        self.assertEqual((c2021["accepted_after_stopping"], c2021["immortal_days"]), ("1", "1"))
        self.assertEqual(cohorts[2022]["ever_accepted"], "0")

    def test_time_varying_and_naive_risk_sets(self) -> None:
        out = self.root / "built"
        se.build(self.posts, self.votes, out)
        tv = {(r["cohort"], int(r["day"]), r["accepted"]): (int(r["at_risk"]), int(r["stopped"]))
              for r in self.table(out, "risk_sets_time_varying.csv")}
        # User 1 (2020): unexposed days 1-6, exposed from day 7 to END.
        self.assertEqual(tv[("2020", 6, "0")], (1, 0))
        self.assertEqual(tv[("2020", 7, "1")], (1, 0))
        self.assertNotIn(("2020", 7, "0"), tv)
        end_day = (se.END - date(2020, 1, 1)).days + 1
        self.assertEqual(tv[("2020", end_day, "1")], (1, 0))
        # 2021: user 2 stops on day 1 unexposed (accepted later), user 3 stops on day 31.
        self.assertEqual(tv[("2021", 1, "0")], (2, 1))
        self.assertEqual(tv[("2021", 31, "0")], (1, 1))
        naive = {(r["cohort"], int(r["day"]), r["ever_accepted"]): (int(r["at_risk"]), int(r["stopped"]))
                 for r in self.table(out, "risk_sets_ever_accepted.csv")}
        # Naively, user 2 counts as accepted from day 1, although the acceptance came after they stopped.
        self.assertEqual(naive[("2021", 1, "1")], (1, 1))
        self.assertEqual(naive[("2021", 1, "0")], (1, 0))
        self.assertEqual(naive[("2020", 1, "1")], (1, 0))

    def test_landmarks(self) -> None:
        out = self.root / "built"
        se.build(self.posts, self.votes, out)
        lm = {(int(r["landmark"]), int(r["days_after"]), r["accepted_by_landmark"]): (int(r["at_risk"]), int(r["stopped"]))
              for r in self.table(out, "risk_sets_landmark.csv")}
        # At day 7: user 1 (accepted day 6), user 3 (not accepted, stops day 31), user 4 (self-accepted only).
        self.assertEqual(lm[(7, 1, "1")], (1, 0))
        self.assertEqual(lm[(7, 1, "0")], (2, 0))
        self.assertEqual(lm[(7, 24, "0")], (2, 1))
        self.assertEqual(lm[(7, 94, "0")], (1, 1))
        # User 1 is censored at END, 1,820 days after the landmark.
        censored = (se.END - date(2020, 1, 1)).days + 1 - 7
        self.assertEqual(lm[(7, censored, "1")], (1, 0))
        self.assertNotIn((7, censored + 1, "1"), lm)

    def test_same_input_same_bytes_and_compare(self) -> None:
        one, two = self.root / "one", self.root / "two"
        se.build(self.posts, self.votes, one)
        se.build(self.posts, self.votes, two)
        self.assertEqual(se.compare(two, one), [])
        (one / "cohorts.csv").write_text("cohort\n", encoding="utf-8")
        self.assertEqual(se.compare(two, one), ["cohorts.csv"])

    def test_archive_pins(self) -> None:
        path = self.root / "site.7z"
        path.write_bytes(b"not really an archive")
        observed = se.check_archive(path, {"bytes": path.stat().st_size, "md5": hashlib.md5(path.read_bytes()).hexdigest()})
        self.assertEqual(observed["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
        with self.assertRaises(se.PinError):
            se.check_archive(path, {"sha1": "0" * 40})
        self.assertTrue(se.URL.endswith("/stackexchange_20251231/stats.stackexchange.com.7z"))
        json.dumps(observed)


if __name__ == "__main__":
    unittest.main()
