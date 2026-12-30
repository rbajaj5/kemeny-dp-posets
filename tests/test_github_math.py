"""Guard against two rendering failures observed in GitHub's Markdown preview."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
MATH = re.compile(r"```math\n(.*?)\n```|\$`(.*?)`\$|\$\$(.*?)\$\$", re.DOTALL)


class GitHubMathTests(unittest.TestCase):
    def test_renderer_regressions(self):
        docs = [ROOT / "README.md", *ROOT.glob("paper/*.md"), *ROOT.glob("notes/*.md")]
        for path in docs:
            source = path.read_text(encoding="utf-8")
            for match in MATH.finditer(source):
                with self.subTest(file=path.name, line=source.count("\n", 0, match.start()) + 1):
                    self.assertNotIn(r"\operatorname", match[0], "GitHub rejects this macro")
                    self.assertNotRegex(
                        match[0], r"<[A-Za-z]", "GitHub can read this as the start of an HTML tag"
                    )
