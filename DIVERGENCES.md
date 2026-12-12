# Divergences & Design Rationale

This project is an independent, unofficial clean-room CSL 1.0.2 implementation of the Harvard Manchester referencing style. It is not affiliated with, endorsed by, or maintained by the University of Manchester.

This document records every intentional difference between `harvard-manchester.csl` and the observable behaviour of the public University of Manchester referencing sources:
1. Public [University of Manchester Library Harvard Guide](https://subjects.library.manchester.ac.uk/referencing/harvard) & [A-Z Style List](https://subjects.library.manchester.ac.uk/referencing/harvardlist)
2. University of Manchester *Harvard Manchester Referencing Style* accessible PDF (2025 edition)
3. Observed citation and bibliography outputs of the University's distributed EndNote output style (v2.5, October 2026)

**Rule 0 (Authority Hierarchy)**: Third-party community `.csl` files are never treated as authoritative. Every rule in this stylesheet derives from consensus across the published University referencing guidance, with internal contradictions and upstream formatting defects resolved across the four sections below.

---

## 1. Objective Bug Fixes Against Published Behaviour

### 1.1 Fixes to Observed EndNote Output Defects

| Source Type | Observed Defect in Distributed EndNote Output | Fix Applied in `harvard-manchester.csl` |
| :--- | :--- | :--- |
| Journal Article | Emits stray double periods or trailing whitespace before the end of an entry when neither DOI nor URL is populated | Clean conditional punctuation; never emits double periods or trailing whitespace |
| Book, Electronic Article, Law Reports | Hardcodes pp. for single pages on electronic articles and law reports, and hardcodes p. for page ranges on reprinted books | Dynamic p. / pp. via CSL `<label variable="page" form="short"/>` |
| Electronic Article / Preprint | Italicises repository and database names on preprints | Renders archive/repository roman (MedArchive \[Preprint\]), matching the guide examples |
| Preprint, Law Reports, Music, Interview | Omits separating space or period immediately before DOI or URL output | Consistent period separator before `access` macro across every item type |
| Systematic Review | Lacks a structured issue slot and italicises trailing whitespace before \[Systematic Review\] | Clean separation: *Synthesis Archive of Systematic Reviews* \[Systematic Review\]. (Issue), Number. |
| Audiovisual, Webpage | Outputs bare Available: without at: or access date on audiovisual entries; risks a stray space inside (Accessed: on webpages | Uses universal Available at: URL (Accessed: D Month YYYY). |
| Electronic Book | Emits redundant period separators on optional series fields | Clean e-book sequence without stray periods |
| Wiki / Reference Entry | Formatting wiki articles as book sections emits a leading (Year). and inserts in before the wiki title | `entry-encyclopedia` without author renders ‘Municipal auditing’, (2019). *OpenWiki*. matching the guide |
| Translated / Classical Book | Emits a stray space before the period after the book title, a stray period after the language name, and double space before Available at: | Clean punctuation and single spacing throughout |
| Report | Emits a double space between \[Type\] and (Number) | Single space between \[Type\] and (Number) |
| Conference Proceedings | Four defects: extra period after Author, Editor, ed./eds. instead of in Editor (ed.), duplicate Year after Date, and .. after Pages | Clean Author (Year). ‘Title’, in Editor (ed.) *Event*, Place, Date. Place: Publisher, pp. X–Y. |
| Grant / Funding Proposal | Omits the period after (Year) | Includes period after (Year)., matching the updated web guide |
| Map, Image, Database | Emits stray spaces around commas/periods in databases and inside \[Medium \], plus misplaced separators on GIS maps | Clean punctuation and spacing across maps, figures, and databases |
| Generic Fallback | Uses In: instead of in and ed instead of edn. | Uses edn. globally and clean book-like generic fallback |
| Newspaper Article | **Critical**: omits the italicised newspaper title completely | Always outputs italicised newspaper title (*The Daily Chronicle*) |
| Law Reports | Leaves a trailing comma after Case: Number, omits the period after the italicised database, and omits space before DOI | Renders Case: CH/2020/APP/0412. *OpenLaw*. https://doi.org/... |
| Personal Communication | **Critical**: template output is corrupted and falls back to newspaper formatting | Clean `personal_communication` output: Author (Year). *Title*. Medium to Recipient, FullDate. |

### 1.2 Fixes to Guide & PDF Typos

| Source Location | Upstream Typo | Fix Applied in `harvard-manchester.csl` |
| :--- | :--- | :--- |
| Prepublication online | Missing punctuation between \[Preprint\] and Available at: in example | Adds period after \[Preprint\]. before `access` block |
| Systematic review | PDF example writes et al. with a preceding comma in-text; bullet order vs example swaps \[Systematic Review\] and (issue), Number | Omits comma before et al. in-text per global rule; follows example order *Database* \[Systematic Review\]. (Issue), Number. |
| Newspaper article | Bullet text specifies a comma after Date while the printed example uses a full stop before Available at: | Uses period before Available at: (comma before page numbers when print pages are present) |
| Discography & Specific Rules | Stray comma before (Year) in a music example, stray Oxford comma in a chapter example, and legacy ed./& slips in PDF text | No comma before (Year), no Oxford comma (A, B and C), and everywhere, edn. everywhere |

---

## 2. Resolutions of Internal Contradictions

Where the distributed EndNote output, the live web guide (Specific rules vs A-Z), and the 2025 PDF conflict internally:

| Topic | Source Conflict | Locked Choice in `harvard-manchester.csl` & Rationale |
| :--- | :--- | :--- |
| Comma before et al. in bibliography | Most A-Z examples use Surname, I., et al.; Specific Rules omits comma in two examples | **With comma** (Sato, K., et al. (2020).) to separate the initial period cleanly from et al. |
| Initials spacing | Most A-Z entries use spaced A. B.; hand-typed Specific Rules use A.B. | **Spaced** (Hargrave, D. J.) matching the main A-Z examples |
| Journal Volume(Issue) spacing | Web rules, Web A-Z, and PDF use 85(11); EndNote output inserts a space 85 (11) | **Compact** (85(11)) matching the explicit Volume/Issue rule |
| Single quotation marks | EndNote journal articles and Specific Rules use curly ‘...’; several other types use straight '...' | **Curly quotes** (‘...’, standard `en-GB` CSL typography) |
| Accessed date day padding | Examples split between 7 September 2023 and 03 June 2024 | **Unpadded day** (7 September 2023, standard CSL `day` numeric) |
| Book chapter (eds.) & pp. punctuation | A-Z uses (eds.) *Book*. Place: Pub, pp.; 2025 PDF uses . pp.; Specific Rules adds a comma after (ed.) | **No comma after (eds.), comma before pp.** (... (eds.) *Book*. Place: Pub, pp. 150–165.) |
| Book with Author + Editor | Specific Rules specifies Edited by R. Duke; translations use Translated by Surname, I.; EndNote omits editor on authored books | **Surname, Initials** (Edited by Bennett, R. and Acosta, E. Z.), uniform with Translated by |
| Financial databases separator | Finance examples use a period (Database. Provider.); bullet text uses a comma | **Period** (Database Name. Provider.), matching the finance examples |
| Report / Gov Doc period before \[Type\] & (Number) | Examples write *Title* \[White Paper\] (Number).; EndNote inserts a period before \[Type\] and places (Number) after publisher | **Omit period** before \[Type\] / (Number), placing both right after title (adds period after title when neither exists) |
| Software / AI (version X) | Guide italicises (version X). \[Computer Programme\].; EndNote leaves (Version X) roman without period | **Follow Guide** (*AssistLLM (version 4.2)*. \[Computer Programme\].) |
| Conference proceedings punctuation | Specific Rules uses commas between proceedings, location, and date; A-Z uses periods | **Commas** (*Proceedings*, Location, Date. Place: Publisher, pp. 237–253.), consistent with book chapters |
| Journal e-locator prefix | Guide shows standard p. e230018. alongside an unprefixed Science formats variant e230018. | **Dual-variable support**: `page` always emits p./pp. (zero-effort Zotero import); CSL `number` (from `number: 103824` in Extra, `page` empty) omits p. cleanly (154, 103824.) |
| Statutes / Acts of Parliament year | Guide writes *Act Title 2021*.; EndNote formats year in brackets outside italics plus country | **Year inside italic title** (*Clean Energy Act 2021*.), matching the guide |
| Film / Broadcast period after Title | Guide includes period inside italics before (Year); EndNote omits period | **Omit period** (*Northern Skies* (2021). Directed by Keller, M.) |
| Universal DOI-first fallback | Older templates ignore DOI on multiple source types; Specific Rules prefers DOI everywhere | **Universal `access` macro** across every item type: prefer https://doi.org/... (no Accessed date), else Available at: URL (Accessed: Date). |
| Range delimiter (pages & dates) | Guides mix ASCII hyphens with occasional en dashes | **Typographic en dashes** (–, U+2013) per CSL `en-GB` publishing standard (pp. 68–76, 4–6 September 2021) |

---

## 3. CSL 1.0.2 & Zotero Engine Constraints

- **Same-Year Disambiguation Ordering**: The published guide states that a, b, c suffixes on multiple works by the same author in the same year follow **order of first appearance in the text**. `harvard-manchester.csl` implements this in CSL 1.0.2 by inserting `<key variable="citation-number"/>` after `author-sort` and `year-date` (retaining `<key variable="title"/>` as a fourth tie-breaker for uncited bibliographies) inside both `<bibliography><sort>` and `<citation><sort>`. Both `pandoc --citeproc` and `citeproc-js` (Zotero/Word) assign 2012a / 2012b in order of first citation and keep collapsed multi-citations ordered ((Alden, 2012a, 2012b)). Native Typst (`citationberg` 0.15.1) assigns suffixes independently of `citation-number` (sorting same-year bibliography entries by title and occasionally omitting suffixes inside large multi-citation clusters), so use `pandoc --citeproc` from CSL-JSON (`--pdf-engine=typst`) when strict first-citation a/b ordering is required in Typst.
- **Approximate Dates (`circa`), Anonymous Fallbacks, & Optional Act `title-short`**: Supports CSL `circa: true` via `<term name="circa" form="short">ca.</term>` and `is-uncertain-date` (ca. 1648, ca. 1240–1260); substitutes italicised `container-title` for unsigned `article-newspaper` items without duplicating the newspaper name in the reference body; scopes `editor` substitution strictly to `book` and `collection` so parent book editors never hijack authorless `chapter`, `paper-conference`, `entry-encyclopedia`, or `interview` entries; adds `composer` fallback on `song` and `musical_score`; supports `archive-place` on archival `manuscript` entries; gates p. on `is-numeric="locator"` to suppress stray labels on no pagination (and Roman numerals in Pandoc); and supports optional `title-short` alongside `issued` on `legislation` for narrative (*Clean Air Act* (2024)) and suppress-author ((2024, sect. 3)) legal citations while preserving *Clean Energy Act 2021* when `title-short` is absent.
- **No-Author Title Formatting (Standalone vs. Part Titles)**: While the Specific Rules "No author" prose generically says to italicise the title when no author is identified (illustrating with a standalone dictionary), applying italics to authorless part works would violate the "Title", Wiki, and Law reports rules and collide visually with italicised parent containers. Accordingly, authorless standalone works italicise the leading title (*Annual market overview* (2023).), whereas authorless part works (`article-journal`, `article`, `article-magazine`, bare `article-newspaper` missing a newspaper name, `chapter`, `paper-conference`, `post-weblog`, `entry-encyclopedia`, `entry-dictionary`, `legal_case`) preserve single quotation marks in both in-text citations and the reference list (‘Unsigned editorial’ (2024). *Journal of Empirical Studies*, 60(1), pp. 1–2.). Except for the dedicated authorless wiki case (‘Municipal auditing’, (2019).), leading part-title entries omit any comma before (Year) to stay consistent with Law reports and standard Author (Year). entries.
- **Particle Sorting & Explicit Range Expansion (`demote-non-dropping-particle="never"`, `page-range-format="expanded"`)**: Keeps non-dropping surname particles (van Berg, de Vries) sorted under their prefix letter where displayed in CSL-JSON engines (V / D; note Typst's `hayagriva` parser treats prefixed surname strings as dropping particles and sorts under the stem letter), and explicitly prevents page-range truncation (14820-35 becomes pp. 14820–14835).
- **Deliberate Field Exclusions**: Deliberately omits `number-of-pages` on `report` (Pandoc 3.14 prints singular p. for multi-page `number-of-pages`; use `page` or `dimensions` for consistent cross-engine output) and deliberately does not fall back to CSL `source` for `archive` on `book` or `article-journal` (Zotero web translators auto-populate Library Catalog into `source`, which would leak catalogue names into normal book and journal references).
- **Extra Field Conventions**: Because Zotero's UI does not expose dedicated input boxes for every CSL 1.0.2 field, clean e-locator opt-in (`number:`), preprints (`status: Preprint`), systematic reviews (`genre: Systematic Review`), reprints (`original-date:`), optional Act short titles (`title-short:`), `circa` dates (`issued: 1648~`), archival places (`archive-place:`), and certain legal/classical types (`Type:`) use Zotero's standard Extra key-value convention.
- **No Ibid**: Deliberately disabled per the published referencing guidance.
- **Universal `<locale>` Override (Typst & Zotero Resilience)**: Using `<locale>` (not restricted by `xml:lang="en-GB"`) alongside `default-locale="en-GB"` ensures Typst's `citationberg` engine (which defaults to `en-US` unless `#set text(lang: "en", region: "gb")` is set) always applies British curly single quotes (‘...’), `punctuation-in-quote="false"`, edn., ca., no date, and en-dash range delimiters across Word, Pandoc, and Typst.
- **Official Schema Validation & `citeproc-js` Parity**: Validated offline against official CSL 1.0.2 RelaxNG (`csl.rng` and `csl-repository.rng`) with 0 errors and all 41 macros verified. Tested against `citeproc-js` (Zotero/Word) across all 26 synthetic fixture cases (97 items across 10 suites) plus Word secondary citation `prefix` behaviour: 23/26 suites (94/97 items, including 4/4 cases in suite 10) and 100% of parenthetical/suppress-author fixture citations match `pandoc --citeproc` byte-for-byte, with 3 engine-level differences:
	- `classic` (ch. 39): `citeproc-js` strips leading locator label words inside CSL `number` (rendering 39 vs ch. 39 in Pandoc).
	- `hearing` (118-42): `citeproc-js` converts internal hyphens inside CSL `number` into en dashes ((118–42) vs (118-42) in Pandoc).
	- Roman numeral pages (i–iv): `citeproc-js` treats Roman numerals strictly as numeric under CSL 1.0.2 `is-numeric="page"` (emitting pp. i–iv rather than i–iv).
- **Native Typst (`citationberg` + Hayagriva YAML) vs Pandoc CSL-JSON**: Native Typst `#bibliography` formats mainstream articles, books, chapters, reports, software, newspapers, and webpages cleanly when exported to Hayagriva YAML (using nested `publisher: { name, location }` for publisher place, `type: audio` for authored podcasts, and moving non-URI access labels such as Subscription Service out of `url.value`). For specialised legal, archival, or database items (`hearing`, `interview`, encyclopedias, open date ranges, `recipient`/`interviewer` roles, and given-name citation disambiguation), `pandoc --citeproc` from Zotero CSL-JSON (`--pdf-engine=typst`) provides lossless CSL 1.0.2 parity.
- **Better BibLaTeX (`.bib`) to Native Typst (`hayagriva` + `citationberg`)**: Zotero Better BibTeX (Better BibLaTeX) exports report and thesis `institution` / `school` fields rather than `publisher`, which Typst's `hayagriva` BibLaTeX parser maps to CSL `authority`, and maps `@dataset` to CSL `software`. `harvard-manchester.csl` adds an `authority` fallback on `report` and `thesis` (when `publisher` is absent) and outputs `publisher` inside `software` so Better BibLaTeX working papers, theses, and financial databases render cleanly in Typst with zero impact on CSL-JSON fixtures. Remaining upstream `hayagriva` (Typst 0.15.1) BibLaTeX parser limits are: `disambiguate-add-givenname` falls back to year suffixes (Mercer, 2016a; Mercer, 2016b), article `eid` and reprint `origdate` are ignored, EDTF date ranges collapse to their end date, `@software` maps to generic `document`, and `@movie`, `@legislation`, `@jurisdiction`, and `@inreference` drop specialised role or container fields. Use `pandoc --citeproc` from CSL-JSON (`--pdf-engine=typst`) when lossless 97/97 rendering is required.
- **Zotero `CSL JSON.js` Import & Podcast `host` Mapping**: Upstream Zotero's `CSL JSON.js` `detectImport()` omits `"software"`, causing CSL-JSON imports containing `"type": "software"` to fail over to third-party translators (Better CSL YAML). Workaround for Zotero CSL-JSON imports: encode software entries as `"type": "book"` alongside `"version"` (which Zotero's `itemFromCSLJSON` maps natively to Software / `computerProgram`) and preserve Extra-only properties (`number:`, `status: Preprint`, `genre:`, `original-date:`, `Type:`) in `"note"`. In addition, `harvard-manchester.csl` resolves CSL `host` alongside `author` cleanly because Zotero maps Podcast (Podcaster) creators to `host`.

---

## 4. Finance & Research-Specific Extensions

- **Finance Working Papers**: Official guides lack a dedicated working-paper category. Both Zotero `report` (\[Working Paper\] + series `number`) and `preprint` / `article` (\[Preprint\] + `archive`) are supported cleanly with universal DOI-first resolution.
- **Financial & Empirical Databases**: Dedicated `dataset` handling supports both unitalicised financial databases (MarketTerminal Pro; EquityPanel Merged. Centre for Empirical Asset Pricing.; CompanyLedger. Meridian Data Services.) and versioned research datasets (‘Title’, (Version X) \[Dataset\].).
