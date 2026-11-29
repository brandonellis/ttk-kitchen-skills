#!/usr/bin/env python3
"""Gate contract test for the shared writing floor (H12, E9, E10).

Reads the four `grep -ciE` gate commands out of
kitchen-hooks/references/hook-writing-floor.md and runs each one, exactly as
written there, through bash on every line of fixtures/gates.txt. The real
grep does the matching, not Python's regex engine, so this proves the same
thing the skills rely on.

Checks:
- the floor still has exactly four gates;
- every must-hit line is counted by its gate, in the UTF-8 locale and in the
  C locale (the curly apostrophe is three bytes there);
- every must-pass line is counted by no gate.

Run by hand before a release: python3 kitchen-evidence/scripts/test_gates.py
Standard library only.
"""
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
FLOOR = HERE.parent.parent / "kitchen-hooks" / "references" / "hook-writing-floor.md"
FIXTURE = HERE / "fixtures" / "gates.txt"
LOCALES = ("en_US.UTF-8", "C")

# A gate is a line in a fenced block that runs grep -ciE on hooks.md.
GATE_LINE = re.compile(r"^\s*(grep -ciE (['\"]).+\2) hooks\.md\s*$")


def read_gates():
    gates = []
    for line in FLOOR.read_text(encoding="utf-8").splitlines():
        m = GATE_LINE.match(line)
        if m:
            gates.append(m.group(1))
    return gates


def read_fixture():
    cases = []
    for n, line in enumerate(FIXTURE.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        expect, sep, text = line.partition("\t")
        if not sep:
            raise ValueError(f"gates.txt line {n} has no tab: {line!r}")
        cases.append((n, expect.strip(), text))
    return cases


def run_gate(command, path, locale):
    """Run one gate command from the floor on one file; return grep's count."""
    env = dict(os.environ, LC_ALL=locale, LANG=locale)
    proc = subprocess.run(
        ["bash", "-c", f"{command} {shlex.quote(str(path))}"],
        capture_output=True, text=True, env=env,
    )
    # grep -c exits 1 when the count is 0; 2 or more is a real error.
    if proc.returncode > 1:
        raise RuntimeError(f"grep failed ({proc.returncode}): {proc.stderr.strip()}")
    return int(proc.stdout.strip() or 0)


class GateContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which("bash") or not shutil.which("grep"):
            raise unittest.SkipTest("bash and grep are needed to run the real gates")
        cls.gates = read_gates()
        cls.cases = read_fixture()
        cls.tmp = tempfile.TemporaryDirectory()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def line_file(self, n, text):
        path = Path(self.tmp.name) / f"line-{n}.txt"
        path.write_text(text + "\n", encoding="utf-8")
        return path

    def test_exactly_four_gates(self):
        self.assertEqual(len(self.gates), 4, f"expected four gates in {FLOOR}, found {self.gates}")

    def test_fixture_covers_every_gate_and_must_pass(self):
        expects = {e for _, e, _ in self.cases}
        self.assertEqual(expects, {"1", "2", "3", "4", "pass"})

    def test_must_hit_lines(self):
        for locale in LOCALES:
            for n, expect, text in self.cases:
                if expect == "pass":
                    continue
                gate = self.gates[int(expect) - 1]
                with self.subTest(locale=locale, line=n, text=text):
                    count = run_gate(gate, self.line_file(n, text), locale)
                    self.assertEqual(count, 1, f"gate {expect} missed {text!r} in {locale}")

    def test_must_pass_lines(self):
        for locale in LOCALES:
            for n, expect, text in self.cases:
                if expect != "pass":
                    continue
                for i, gate in enumerate(self.gates, 1):
                    with self.subTest(locale=locale, line=n, gate=i, text=text):
                        count = run_gate(gate, self.line_file(n, text), locale)
                        self.assertEqual(count, 0, f"gate {i} wrongly matched {text!r} in {locale}")

    def test_whole_fixture_counts(self):
        """The gates as a skill runs them: once each over a whole file."""
        hits = [t for _, e, t in self.cases if e != "pass"]
        path = Path(self.tmp.name) / "hits.txt"
        path.write_text("\n".join(hits) + "\n", encoding="utf-8")
        total = sum(run_gate(g, path, "en_US.UTF-8") for g in self.gates)
        self.assertGreaterEqual(total, len(hits))


if __name__ == "__main__":
    unittest.main(verbosity=1)
