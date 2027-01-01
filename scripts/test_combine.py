import subprocess
import tempfile
import unittest
from pathlib import Path

from bundle_header import bundle
from _internal.project_paths import INCLUDE_ROOT


class CombineTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.main = self.root / "main.cpp"
        self.output = self.root / "submit.cpp"

    def combine(self, source, *args, status=0):
        self.main.write_text(source, encoding="utf-8")
        result = subprocess.run(
            [str(Path(__file__).with_name("combine.py").resolve()), "--no-clipboard", *args],
            cwd=self.root, capture_output=True,
        )
        self.assertEqual(result.returncode, status, result.stderr)
        return self.output.read_text(encoding="utf-8")

    def test_default(self):
        (self.root / "local.hpp").write_text("modint x;\n", encoding="utf-8")
        text = self.combine('#include "all"\n#include "local.hpp"\nint main() { UnionFind uf(3); }')
        self.assertIn("static_modint_998244353.hpp", text)
        self.assertIn("static_modint.hpp", text)
        self.assertIn("union_find.hpp", text)
        self.assertNotIn("weighted_union_find.hpp", text)
        self.assertNotIn("convolution.hpp", text)

    def test_category_and_explicit(self):
        text = self.combine('#include "math/all"\n#include "math/crt.hpp"\nint main() { return is_prime(7); }', "--prune")
        self.assertIn("crt.hpp", text)
        self.assertNotIn("factorize.hpp", text)

    def test_full_and_fallback(self):
        source = '#include "all"\n#define JOIN(a,b) a##b\nJOIN(Union,Find) uf(2);'
        full = self.combine(source, "--full")
        self.assertEqual(full, bundle(self.main, [INCLUDE_ROOT]))
        self.assertEqual(self.combine(source), full)
        self.assertEqual(self.combine(source + "\n#error invalid", status=1), full)


if __name__ == "__main__":
    unittest.main()
