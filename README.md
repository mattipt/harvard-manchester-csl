# Harvard Manchester CSL (`harvard-manchester.csl`)

> **Disclaimer**: This is an independent, unofficial clean-room **CSL 1.0.2** implementation of the **Harvard Manchester** referencing style for **Zotero & Microsoft Word**, **Typst**, and **Pandoc**. It is not affiliated with, endorsed by, or maintained by the University of Manchester.

> **Status**: CSL 1.0.2 RelaxNG validated; `pandoc --citeproc` & `citeproc-js` cross-engine parity verified (v1.0.0).

---

## Why This Stylesheet Exists

Existing community CSL files diverge significantly from the published [University of Manchester Library Harvard Guide](https://subjects.library.manchester.ac.uk/referencing/harvard) (truncating 3-author citations instead of 4+, omitting commas in parenthetical citations, outputting retired \[online\] tags, omitting DOIs, formatting editors with &, and lacking specialised item types).

This project provides:
- **Broad coverage** across the source types documented in the public University of Manchester Library Harvard Guide, alongside additional academic, legal, archival, and finance categories.
- **Automated TDD verification** against an original synthetic CSL-JSON fixture corpus using `pandoc --citeproc`, `xmllint`, and official CSL 1.0.2 RelaxNG schemas.
- **Full transparency**: every formatting choice, bug resolution against published outputs, and processor constraint is documented in [DIVERGENCES.md](DIVERGENCES.md).

---

## Installation & Usage

### Microsoft Word (via Zotero 7 / 8)

1. **Install the style in Zotero**: Download `harvard-manchester.csl`, then open Zotero and go to **Settings -> Cite -> Styles -> +** (or double-click `harvard-manchester.csl`).
2. **Select the style in Word**: Open your Word document, go to the **Zotero** ribbon tab, click **Document Preferences**, and choose **Harvard Manchester (University of Manchester)**.
3. **Insert in-text citations**:
	- **Parenthetical citation**: Click **Add/Edit Citation**, search for your item, and press Enter -> (Aldridge, 2008).
	- **Narrative citation**: Write the author name in your sentence (e.g. "Bramwell"), click **Add/Edit Citation**, select the item inside the red Zotero bar, and tick **Omit Author** -> Bramwell (2022).
	- **Page & range locators**: Click the selected item inside the citation bar and type the page or range in the **Page** box -> (Barton, 2007, pp. 79–80). For lowercase Roman numeral pages (e.g. iv), Zotero's `citeproc-js` engine treats Roman numerals as numeric and prepends p.; leave **Page** empty and type `, iv` in the **Suffix** box instead -> (Jones, 2018, iv). Non-numeric page text (such as no pagination) automatically omits the p. prefix.
	- **Multi-citation clusters**: Add two or more works in the same citation bar; the stylesheet sorts them automatically in chronological order -> (Devereux, 2014; Halvorsen, 2016). Same-author same-year works receive a, b, c suffixes by order of first appearance in the text -> (Alden, 2012a, 2012b).
	- **Secondary citations ("cited in")**: Type `cited in ` into the **Prefix** field of the secondary work in the citation bar so live Zotero fields remain intact -> (AuthorA, YearA, cited in AuthorB, YearB).
4. **URLs on paper articles**: Under Zotero **Settings -> Cite -> Styles**, tick **Include URLs of paper articles in references** if you cite online-only journal, magazine, or newspaper articles that lack a DOI or page range.
5. **Insert & update the Reference List**: Place the cursor under your Reference List heading and click **Add/Edit Bibliography**. Whenever you edit items or Extra fields in Zotero, click **Refresh** on the Word **Zotero** tab. Keep live Zotero fields active while drafting; only use **Unlink Citations** on a separate final copy before submission.
6. **Word paragraph styling**: The stylesheet sets `hanging-indent="false"` and blank-line entry spacing (`entry-spacing="1"`), producing left-aligned references separated by a blank line inside Word's Bibliography paragraph style.

### Typst

#### Option A1: Native Typst with Better BibTeX (Better BibLaTeX `.bib`)

In Zotero, export your collection using **Better BibLaTeX** (optionally with **Keep updated** enabled), then point Typst directly at the `.bib` file and `harvard-manchester.csl`:

```typst
#set text(lang: "en", region: "gb")

#bibliography("references.bib", style: "harvard-manchester.csl")
```

This workflow handles articles, books, chapters, reports (`institution`), theses (`institution`/`school`), approximate ca. dates (`1648~`), patents, financial databases (`@dataset`), newspapers, and webpages directly in `typst compile`.

#### Option A2: Native Typst with Hayagriva (`.yml`)

```typst
#set text(lang: "en", region: "gb")

#bibliography("references.yml", style: "harvard-manchester.csl")
```

Hayagriva `.yml` additionally preserves `@software` version tags (`type: repository`), though both native Typst formats remain subject to upstream `hayagriva`/`citationberg` limits on specialised legal, archival, `eid`, `origdate`, open date-range fields, non-dropping surname particles (parsed as dropping particles), and strict first-citation a/b suffix ordering. Use Pandoc `--citeproc` when full CSL 1.0.2 parity is required.

#### Option B: Pandoc `--citeproc` to Typst (Lossless CSL 1.0.2)

```bash
# Export CSL-JSON from Zotero (File -> Export Library -> CSL JSON)
pandoc paper.md --citeproc --bibliography references.json --csl harvard-manchester.csl -o paper.typ
typst compile paper.typ paper.pdf
```

### Pandoc (`.docx` / `.pdf` / HTML)

```bash
pandoc paper.md --citeproc --bibliography references.json --csl harvard-manchester.csl -o paper.pdf
```

---

## Zotero Field & Extra Mapping Conventions

Most sources map directly using Zotero's native UI fields. Use Zotero's Extra field for the few CSL 1.0.2 properties that Zotero does not expose as dedicated UI boxes:

| Use Case | Zotero Item Type | Recommended Fields / Extra Syntax | Example Output |
| :--- | :--- | :--- | :--- |
| Clean article e-locator (omit p.) | Journal Article | Leave Pages empty; add `number: 103824` in Extra | *Review of Empirical Finance*, 154, 103824. |
| Default e-locator (with p.) | Journal Article | Standard Pages field (e230018 or 103824) | *Computational Systems Letters*, 3(1), p. e230018. |
| Preprint / Online Ahead of Print | Preprint (or Journal Article) | Archive and `status: Preprint` in Extra | *Clinical Methods Open*, 5(1), pp. 69–77, MedArchive \[Preprint\]. |
| Systematic review | Journal Article | `genre: Systematic Review` in Extra | *Synthesis Archive of Systematic Reviews* \[Systematic Review\]. (6), SR013326. |
| Book with Author + Editor | Book | Populate both Author and Editor | *Title*. Edited by Bennett, R. and Acosta, E. Z. |
| Reprint / Facsimile edition | Book | Add `original-date: 2016` and reprint details in Edition / Extra | *Maritime trade and provincial ports*. Reprint, London: Harbour Press, 2021. |
| Approximate publication date (ca.) | Book / Manuscript | Add `issued: 1648~` in Extra (CSL-JSON `circa: true`) | Harlow, T. (ca. 1648). *Early monetary tract*. |
| Act short citation form (optional) | Statute | Full Title (Clean Air Act 2024); add `title-short: Clean Air Act` in Extra + Date 2024 | (*Clean Air Act* 2024); (2024, sect. 3) |
| Unsigned newspaper editorial | Newspaper Article | Leave Author empty; populate Publication (The Daily Chronicle) and Date | *The Daily Chronicle* (2023). ‘Editorial on monetary policy’, 25 January. |
| Classical audio recording | Audio Recording | Populate Composer when Author / performer is omitted | Bellini, A. (1791). *Concerto in G minor*. \[CD\]. Harmony Classics. |
| Finance working paper | Report | Report Type (Working Paper), Report Number | *Title* \[Working Paper\] (Working Paper No. 31234). |
| British / ISO standard | Standard | Number, Title, Publisher, `genre: Marine vessels` | *NS ISO 14886:2018 Marine engineering...* London: National Standards Board \[Marine vessels\]. |
| Dataset with version | Dataset | Version, `genre: Dataset` | Author (Year). ‘Title’, (Version 1.0) \[Dataset\]. |
| Theatre programme | Document | `genre: Theatre Programme`, `event-date`, Publisher, Place | *The Winter Harbour*, 12 May 2019, \[Theatre Programme\]. Riverside Playhouse: Bristol. |

---

## Running the Test Suite

All fixture records in `tests/fixtures/` are synthetic, standalone bibliographic entries licensed under MIT.

Requirements: `python3` (stdlib only), `pandoc` (3.14 recommended; requires built-in `citeproc` 0.9+ for `is-numeric="locator"`), `xmllint`, `jing` with the official CSL 1.0.2 RelaxNG schemas (`csl.rnc` and `csl-repository.rnc` from `citation-style-language/schema`), and optionally `node` with the `citeproc` npm package plus `locales-en-GB.xml` for cross-engine `citeproc-js` parity checks.

```bash
# Validate XML well-formedness and official CSL 1.0.2 RelaxNG schemas
xmllint --noout harvard-manchester.csl
jing -c /path/to/csl.rnc harvard-manchester.csl
jing -c /path/to/csl-repository.rnc harvard-manchester.csl

# Run XML, macro integrity, CSL-JSON fixture, and Zotero/BibLaTeX compatibility tests
python3 -m unittest discover -s tests -v

# Optional: cross-engine citeproc-js (Zotero / Word) parity verification
NODE_PATH=/path/to/node_modules CSL_LOCALE_PATH=/path/to/locales-en-GB.xml node tests/verify_citeproc_js.mjs
```

---

## Licence

- `harvard-manchester.csl`: [CC-BY-SA-3.0](https://creativecommons.org/licenses/by-sa/3.0/)
- `tests/` and documentation: [MIT](LICENSE)
