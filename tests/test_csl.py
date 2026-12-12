"""Automated TDD test suite for harvard-manchester.csl using xmllint and Pandoc citeproc."""

from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parent.parent
CSL_PATH = REPO_ROOT / "harvard-manchester.csl"
FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"
CSL_NS = "{http://purl.org/net/xbiblio/csl}"
PRESERVED_TAGS = {"em", "strong", "i", "b"}


class _CiteprocHtmlParser(HTMLParser):
    """Extract rendered citation spans and bibliography entries from Pandoc HTML."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.citations: list[str] = []
        self.bibliography: list[str] = []
        self._in_citation = False
        self._citation_span_depth = 0
        self._citation_buf: list[str] = []
        self._in_bib_entry = False
        self._bib_div_depth = 0
        self._bib_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        classes = set((attr_map.get("class") or "").split())

        if self._in_citation:
            if tag == "span":
                self._citation_span_depth += 1
            elif tag in PRESERVED_TAGS:
                self._citation_buf.append(f"<{tag}>")
            return

        if tag == "span" and "citation" in classes:
            self._in_citation = True
            self._citation_span_depth = 1
            self._citation_buf = []
            return

        if self._in_bib_entry:
            if tag == "div":
                self._bib_div_depth += 1
            elif tag in PRESERVED_TAGS:
                self._bib_buf.append(f"<{tag}>")
            return

        if tag == "div" and "csl-entry" in classes:
            self._in_bib_entry = True
            self._bib_div_depth = 1
            self._bib_buf = []

    def handle_endtag(self, tag: str) -> None:
        if self._in_citation:
            if tag == "span":
                self._citation_span_depth -= 1
                if self._citation_span_depth == 0:
                    self.citations.append("".join(self._citation_buf))
                    self._in_citation = False
            elif tag in PRESERVED_TAGS:
                self._citation_buf.append(f"</{tag}>")
            return

        if self._in_bib_entry:
            if tag == "div":
                self._bib_div_depth -= 1
                if self._bib_div_depth == 0:
                    rendered = "".join(self._bib_buf).strip("\r\n")
                    self.bibliography.append(rendered)
                    self._in_bib_entry = False
            elif tag in PRESERVED_TAGS:
                self._bib_buf.append(f"</{tag}>")

    def handle_data(self, data: str) -> None:
        if self._in_citation:
            self._citation_buf.append(data)
        elif self._in_bib_entry:
            self._bib_buf.append(data)


def run_pandoc_citeproc(
    items: list[dict],
    citations: list[dict],
    nocite_ids: list[str] | None = None,
) -> tuple[list[str], list[str]]:
    """Render CSL-JSON items and Markdown citations via pandoc --citeproc."""
    lines = [f"CITE_{idx}: {entry['markdown']}" for idx, entry in enumerate(citations)]
    if nocite_ids:
        nocite_block = ", ".join(f"@{cid}" for cid in nocite_ids)
        md_input = f"---\nnocite: |\n  {nocite_block}\n---\n\n" + "\n\n".join(lines) + "\n"
    else:
        md_input = "\n\n".join(lines) + "\n"

    with tempfile.TemporaryDirectory() as tmpdir:
        bib_path = Path(tmpdir) / "bib.json"
        bib_path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

        proc = subprocess.run(
            [
                "pandoc",
                "--citeproc",
                "--wrap=none",
                "-M",
                "link-bibliography=false",
                "--bibliography",
                str(bib_path),
                "--csl",
                str(CSL_PATH),
                "-f",
                "markdown",
                "-t",
                "html",
            ],
            input=md_input,
            text=True,
            capture_output=True,
            check=False,
        )
        if proc.returncode != 0:
            raise AssertionError(
                f"CSL_CITEPROC_CRASH: pandoc exited {proc.returncode}: {proc.stderr.strip()}"
            )

    parser = _CiteprocHtmlParser()
    parser.feed(proc.stdout)
    parser.close()
    return parser.citations, parser.bibliography


class TestCslValidity(unittest.TestCase):
    """Validate XML structure and required CSL 1.0.2 metadata."""

    def test_xml_well_formed(self) -> None:
        proc = subprocess.run(
            ["xmllint", "--noout", str(CSL_PATH)],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(
            proc.returncode,
            0,
            f"CSL_XML_INVALID: xmllint failed: {proc.stderr.strip()}",
        )

    def test_csl_info_metadata(self) -> None:
        tree = ET.parse(CSL_PATH)
        root = tree.getroot()
        self.assertEqual(root.tag, f"{CSL_NS}style")
        self.assertEqual(root.attrib.get("version"), "1.0")
        self.assertEqual(root.attrib.get("class"), "in-text")
        self.assertEqual(root.attrib.get("default-locale"), "en-GB")
        self.assertEqual(root.attrib.get("page-range-format"), "expanded")
        self.assertEqual(root.attrib.get("demote-non-dropping-particle"), "never")

        info = root.find(f"{CSL_NS}info")
        self.assertIsNotNone(info, "Missing <info> element")
        assert info is not None
        self.assertTrue((info.findtext(f"{CSL_NS}title") or "").strip())
        self.assertEqual(
            (info.findtext(f"{CSL_NS}id") or "").strip(),
            "https://github.com/mattipt/harvard-manchester-csl",
        )

        category = info.find(f"{CSL_NS}category")
        self.assertIsNotNone(category, "Missing <category> element")
        assert category is not None
        self.assertEqual(category.attrib.get("citation-format"), "author-date")

        rights = info.find(f"{CSL_NS}rights")
        self.assertIsNotNone(rights, "Missing <rights> element")
        assert rights is not None
        self.assertIn("by-sa/3.0", rights.attrib.get("license", ""))

    def test_macro_integrity(self) -> None:
        root = ET.parse(CSL_PATH).getroot()
        macro_names = [m.attrib["name"] for m in root.findall(f"{CSL_NS}macro")]
        duplicates = sorted({m for m in macro_names if macro_names.count(m) > 1})
        self.assertEqual(duplicates, [], f"Duplicate macro names: {duplicates}")

        defined = set(macro_names)
        referenced = {
            el.attrib["macro"] for el in root.iter() if "macro" in el.attrib
        }
        missing = sorted(referenced - defined)
        unused = sorted(defined - referenced)
        self.assertEqual(missing, [], f"Undefined macro calls: {missing}")
        self.assertEqual(unused, [], f"Unused macro definitions: {unused}")


class TestZoteroAndBibLaTeXCompat(unittest.TestCase):
    """Verify Zotero Podcast host creator mapping and BibLaTeX report/thesis authority fallback."""

    def test_zotero_podcast_host_creator(self) -> None:
        podcast_item = {
            "id": "podcast_host_compat",
            "type": "broadcast",
            "host": [{"literal": "Global Radio Service"}],
            "issued": {"date-parts": [[2022, 6, 2]]},
            "title": "Do we need orbital research stations?",
            "genre": "Podcast",
            "URL": "https://example.org/podcasts/orbital-stations",
            "accessed": {"date-parts": [[2022, 9, 2]]},
        }
        cites, bib = run_pandoc_citeproc(
            [podcast_item], [{"markdown": "[@podcast_host_compat]"}]
        )
        self.assertEqual(cites, ["(Global Radio Service, 2022)"])
        self.assertEqual(
            bib,
            [
                "Global Radio Service (2022). <em>Do we need orbital research stations?</em> [Podcast]. 2 June. Available at: https://example.org/podcasts/orbital-stations (Accessed: 2 September 2022)."
            ],
        )

    def test_report_and_thesis_authority_fallback(self) -> None:
        items = [
            {
                "id": "rep_auth",
                "type": "report",
                "author": [
                    {"family": "Hawthorne", "given": "Eugene F."},
                    {"family": "Sinclair", "given": "Kenneth R."},
                ],
                "issued": {"date-parts": [[2023]]},
                "title": "Expected returns across market regimes",
                "genre": "Working Paper",
                "number": "Working Paper No. 31234",
                "authority": "Institute for Financial Research",
                "publisher-place": "Cambridge",
                "DOI": "10.5555/wp.2023.31234",
            },
            {
                "id": "thesis_auth",
                "type": "thesis",
                "author": [{"family": "Gallagher", "given": "Nora"}],
                "issued": {"date-parts": [[2020]]},
                "title": "Governance dynamics in regulated utility markets",
                "genre": "Unpublished doctoral thesis",
                "authority": "St Jude College",
                "publisher-place": "Bristol",
            },
        ]
        cites, bib = run_pandoc_citeproc(
            items, [{"markdown": "[@rep_auth]"}, {"markdown": "[@thesis_auth]"}]
        )
        self.assertEqual(cites, ["(Hawthorne and Sinclair, 2023)", "(Gallagher, 2020)"])
        self.assertEqual(
            bib,
            [
                "Gallagher, N. (2020). <em>Governance dynamics in regulated utility markets</em>. Unpublished doctoral thesis, St Jude College, Bristol.",
                "Hawthorne, E. F. and Sinclair, K. R. (2023). <em>Expected returns across market regimes</em> [Working Paper] (Working Paper No. 31234). Cambridge: Institute for Financial Research. https://doi.org/10.5555/wp.2023.31234.",
            ],
        )

    def test_legislation_narrative_and_anonymous_newspaper_narrative(self) -> None:
        items = [
            {
                "id": "act_short_2024",
                "type": "legislation",
                "title": "Clean Air Act 2024",
                "title-short": "Clean Air Act",
                "issued": {"date-parts": [[2024]]},
                "URL": "https://example.org/clean-air-act",
            },
            {
                "id": "chronicle_anon2023",
                "type": "article-newspaper",
                "container-title": "The Daily Chronicle",
                "issued": {"date-parts": [[2023, 1, 25]]},
                "title": "Editorial on monetary policy",
                "URL": "https://example.org/editorial",
            },
        ]
        cites, _ = run_pandoc_citeproc(
            items,
            [
                {"markdown": "@act_short_2024"},
                {"markdown": "@chronicle_anon2023"},
            ],
        )
        self.assertEqual(
            cites,
            [
                "<em>Clean Air Act</em> (2024)",
                "<em>The Daily Chronicle</em> (2023)",
            ],
        )


class TestHarvardManchesterFixtures(unittest.TestCase):
    """Fixture-driven CSL-JSON conformance tests (populated dynamically)."""

    maxDiff = None


def _make_fixture_test(fixture_file: str, case: dict):
    def test_method(self: unittest.TestCase) -> None:
        citations_cfg = case.get("citations", [])
        nocite_ids = case.get("nocite_ids")
        actual_cites, actual_bib = run_pandoc_citeproc(
            case["items"], citations_cfg, nocite_ids=nocite_ids
        )

        expected_cites = [c["expected"] for c in citations_cfg]
        self.assertEqual(
            len(actual_cites),
            len(expected_cites),
            f"[{fixture_file}:{case['id']} ({case['spec_ref']})] citation cluster count mismatch",
        )
        for idx, (exp_c, act_c) in enumerate(zip(expected_cites, actual_cites)):
            self.assertEqual(
                act_c,
                exp_c,
                f"CSL_CITATION_MISMATCH [{fixture_file}:{case['id']} #{idx} ({case['spec_ref']})]",
            )

        expected_bib = case.get("expected_bibliography", [])
        self.assertEqual(
            len(actual_bib),
            len(expected_bib),
            f"CSL_SORT_MISMATCH [{fixture_file}:{case['id']} ({case['spec_ref']})] bib count mismatch: got {actual_bib}",
        )
        for idx, (exp_b, act_b) in enumerate(zip(expected_bib, actual_bib)):
            self.assertEqual(
                act_b,
                exp_b,
                f"CSL_BIB_MISMATCH [{fixture_file}:{case['id']} ref#{idx} ({case['spec_ref']})]",
            )

    test_method.__name__ = f"test_{re.sub(r'[^a-zA-Z0-9]+', '_', Path(fixture_file).stem)}__{case['id']}"
    return test_method


def _register_fixture_tests() -> None:
    for path in sorted(FIXTURES_DIR.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for case in data["cases"]:
            fn = _make_fixture_test(path.name, case)
            setattr(TestHarvardManchesterFixtures, fn.__name__, fn)


_register_fixture_tests()


if __name__ == "__main__":
    unittest.main()
