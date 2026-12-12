/**
 * Cross-engine citeproc-js (Zotero / Word engine) parity verification runner.
 * MIT License: validates harvard-manchester.csl against all JSON TDD fixtures.
 */

import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const CSL = require("citeproc");

const THIS_DIR = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(THIS_DIR, "..");
const CSL_PATH = path.join(REPO_ROOT, "harvard-manchester.csl");
const FIXTURES_DIR = path.join(THIS_DIR, "fixtures");
const LOCALE_PATH = process.env.CSL_LOCALE_PATH;

function normalizeHtml(html) {
  let out = html.trim();
  // Unwrap citeproc-js outer bibliography container if present
  const bibMatch = out.match(/^<div class="csl-entry">([\s\S]*)<\/div>$/);
  if (bibMatch) {
    out = bibMatch[1].trim();
  }
  out = out.replace(/<i>/g, "<em>").replace(/<\/i>/g, "</em>");
  out = out.replace(/<b>/g, "<strong>").replace(/<\/b>/g, "</strong>");
  out = out.replace(/&#38;/g, "&amp;").replace(/&#60;/g, "<").replace(/&#62;/g, ">");
  // Normalise plain '&' in HTML text (Pandoc emits &amp; in HTML while JSON compares converted charrefs, wait: let's check!)
  return out;
}

function decodeHtmlForCompare(html) {
  // Match Python HTMLParser(convert_charrefs=True): decode entities outside tags or globally for &amp;
  return normalizeHtml(html).replace(/&amp;/g, "&");
}

function parseMarkdownCitation(md) {
  const trimmed = md.trim();
  if (trimmed.startsWith("[") && trimmed.endsWith("]")) {
    const inner = trimmed.slice(1, -1);
    const parts = inner.split(";").map((s) => s.trim());
    const citationItems = parts.map((part) => {
      const m = part.match(/^(-?)@([^\s,\]]+)(?:,\s*(.+))?$/);
      if (!m) {
        throw new Error(`Unsupported bracket citation syntax: ${part}`);
      }
      const item = { id: m[2] };
      if (m[1] === "-") {
        item["suppress-author"] = true;
      }
      if (m[3]) {
        const rawLoc = m[3].trim();
        const braced = rawLoc.match(/^\{(.+)\}$/);
        if (braced) {
          item.label = "page";
          item.locator = braced[1].trim();
        } else {
          const prefixed = rawLoc.match(/^(pp?\.|ch(?:ap)?\.|sect?\.)\s*(.+)$/);
          if (!prefixed) {
            throw new Error(`Unsupported locator syntax in bracket citation: ${part}`);
          }
          const prefix = prefixed[1];
          if (prefix.startsWith("p")) {
            item.label = "page";
          } else if (prefix.startsWith("ch")) {
            item.label = "chapter";
          } else if (prefix.startsWith("sec")) {
            item.label = "section";
          }
          item.locator = prefixed[2].trim();
        }
      }
      return item;
    });
    return { citationItems, properties: { noteIndex: 0 } };
  }

  const m = trimmed.match(/^@([^\s\[]+)(?:\s*\[(pp?\.\s*)(.+)\])?$/);
  if (!m) {
    throw new Error(`Unsupported narrative citation syntax: ${trimmed}`);
  }
  const item = { id: m[1] };
  if (m[3]) {
    item.label = "page";
    item.locator = m[3].trim();
  }
  return { citationItems: [item], properties: { noteIndex: 0, mode: "composite" } };
}

function runCase(styleXml, localeXml, suiteName, testCase) {
  const itemMap = Object.fromEntries(
    testCase.items.map((item) => [item.id, structuredClone(item)])
  );
  const sys = {
    retrieveLocale: () => localeXml,
    retrieveItem: (id) => structuredClone(itemMap[id]),
  };
  const engine = new CSL.Engine(sys, styleXml, "en-GB", true);

  const renderedCites = [];
  const citationsPre = [];

  for (let i = 0; i < (testCase.citations || []).length; i++) {
    const cluster = parseMarkdownCitation(testCase.citations[i].markdown);
    cluster.citationID = `cit_${i}`;
    const res = engine.processCitationCluster(cluster, citationsPre, []);
    for (const [idx, txt] of res[1]) {
      renderedCites[idx] = decodeHtmlForCompare(txt);
    }
    citationsPre.push([cluster.citationID, 0]);
  }

  if (testCase.nocite_ids && testCase.nocite_ids.length > 0) {
    engine.updateUncitedItems(testCase.nocite_ids);
  }

  const bib = engine.makeBibliography();
  const renderedBib = (bib && bib[1] ? bib[1] : []).map(decodeHtmlForCompare);

  const mismatches = [];
  const expectedCites = (testCase.citations || []).map((c) =>
    decodeHtmlForCompare(c.expected)
  );
  if (renderedCites.length !== expectedCites.length) {
    mismatches.push(
      `Citation count mismatch: expected ${expectedCites.length}, got ${renderedCites.length}`
    );
  } else {
    for (let i = 0; i < expectedCites.length; i++) {
      if (renderedCites[i] !== expectedCites[i]) {
        mismatches.push(
          `Citation #${i} mismatch (${testCase.citations[i].markdown}):\n    expected: ${expectedCites[i]}\n    actual:   ${renderedCites[i]}`
        );
      }
    }
  }

  const expectedBib = (testCase.expected_bibliography || []).map(
    decodeHtmlForCompare
  );
  if (renderedBib.length !== expectedBib.length) {
    mismatches.push(
      `Bibliography count mismatch: expected ${expectedBib.length}, got ${renderedBib.length}`
    );
  } else {
    for (let i = 0; i < expectedBib.length; i++) {
      if (renderedBib[i] !== expectedBib[i]) {
        mismatches.push(
          `Bib #${i} mismatch:\n    expected: ${expectedBib[i]}\n    actual:   ${renderedBib[i]}`
        );
      }
    }
  }

  return mismatches;
}

function runWordPluginSecondaryCitationCheck(styleXml, localeXml) {
  const items = {
    a: {
      id: "a",
      type: "book",
      author: [{ family: "Aldridge", given: "Thomas Henry" }],
      issued: { "date-parts": [[2008]] },
      title: "Ethics in corporate reporting",
      publisher: "Mercia Books",
    },
    b: {
      id: "b",
      type: "book",
      author: [{ family: "Bramwell", given: "Claire" }],
      issued: { "date-parts": [[2022]] },
      title: "Corporate accountability in practice",
      publisher: "Northbridge Press",
    },
  };
  const sys = {
    retrieveLocale: () => localeXml,
    retrieveItem: (id) => structuredClone(items[id]),
  };
  const engine = new CSL.Engine(sys, styleXml, "en-GB", true);
  const res = engine.processCitationCluster(
    {
      citationID: "word_sec",
      citationItems: [{ id: "b", prefix: "cited in " }],
      properties: { noteIndex: 0 },
    },
    [],
    []
  );
  const actual = res[1][0][1];
  const expected = "(cited in Bramwell, 2022)";
  if (actual !== expected) {
    return [`Word secondary citation prefix mismatch: expected ${expected}, got ${actual}`];
  }
  return [];
}

function main() {
  if (!LOCALE_PATH || !fs.existsSync(LOCALE_PATH)) {
    console.error(
      "Missing locale XML. Set CSL_LOCALE_PATH=/path/to/locales-en-GB.xml"
    );
    process.exit(2);
  }
  const styleXml = fs.readFileSync(CSL_PATH, "utf8");
  const localeXml = fs.readFileSync(LOCALE_PATH, "utf8");

  const fixtureFiles = fs
    .readdirSync(FIXTURES_DIR)
    .filter((f) => f.endsWith(".json"))
    .sort();

  let totalCases = 0;
  let passedCases = 0;
  const failures = [];

  for (const file of fixtureFiles) {
    const data = JSON.parse(
      fs.readFileSync(path.join(FIXTURES_DIR, file), "utf8")
    );
    for (const tc of data.cases) {
      totalCases += 1;
      const mismatches = runCase(styleXml, localeXml, data.suite, tc);
      if (mismatches.length === 0) {
        passedCases += 1;
        console.log(`PASS  ${file}::${tc.id}`);
      } else {
        console.log(`FAIL  ${file}::${tc.id}`);
        for (const msg of mismatches) {
          console.log(`  - ${msg}`);
        }
        failures.push(`${file}::${tc.id}`);
      }
    }
  }

  const wordMismatches = runWordPluginSecondaryCitationCheck(styleXml, localeXml);
  if (wordMismatches.length === 0) {
    console.log("PASS  word_plugin::secondary_citation_prefix");
  } else {
    console.log("FAIL  word_plugin::secondary_citation_prefix");
    for (const msg of wordMismatches) console.log(`  - ${msg}`);
    failures.push("word_plugin::secondary_citation_prefix");
  }

  console.log(`\nciteproc-js summary: ${passedCases}/${totalCases} fixture cases passed (+ Word secondary check).`);
  if (failures.length > 0) {
    process.exit(1);
  }
}

main();
