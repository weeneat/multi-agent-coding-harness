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
