from .test_tree import Repo
from unittest import TestCase

from code_harness.indexer import scan


class Symbols(TestCase):
    def test_nested(self):
        symbols, imports, calls = scan(
            "import os, sys\nfrom . import helper\nclass A:\n"
            " @staticmethod\n async def f(x: int = 1) -> str:\n  return helper.g(x)"
        )
        self.assertEqual(symbols[0], (3, 6, "class A"))
        self.assertEqual(symbols[1], (4, 6, "async def A.f(x: int=1) -> str"))
        self.assertEqual(imports, {"os", "sys", ".helper"})
        self.assertIn(("A.f", "helper.g"), calls)


class Graph(Repo):
    def test_order(self):
        from code_harness.indexer import index
        from code_harness.sandbox import git

        (self.repo / "p").mkdir()
        (self.repo / "p/z.py").write_text("def z(): pass")
        (self.repo / "p/c.py").write_text("from .z import z")
        (self.repo / "broken.py").write_text("def ???")
        git(self.repo, "add", ".")
        records = index(self.repo)
        self.assertEqual(next(iter(records)), "p/z.py")
        self.assertFalse(records["broken.py"][0])

    def test_budget(self):
        from code_harness.indexer import repo_map, slices

        path = "π.py"
        text = "a = 1\ndef f(): pass\n"
        (self.repo / path).write_text(text)
        records = {path: scan(text + "def " + "f" * 1600 + "(): pass")}
        for budget in (0, 16, 17, 1499):
            self.assertLessEqual(len(repo_map(records, budget).encode()), budget)
        self.assertIn("def f()", repo_map(records))
        self.assertEqual(slices(self.repo, records, {path: 2})[path], "def f(): pass\n")
        with self.assertRaises(ValueError):
            slices(self.repo, records, {path: 1})
