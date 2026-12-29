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
