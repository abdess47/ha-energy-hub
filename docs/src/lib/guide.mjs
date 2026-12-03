// Reads the pages of the guide (content/*.md) and renders their Markdown with the guide's own blocks:
//   ![alt](shot:panel-overview|700)   a screenshot of the repo's screenshots/, its dark twin shown with a dark theme
//                                     (named <name>-dark.png, or as guide.config.mjs's shot(name, dark) says)
//   > [!SUMMARY] / [!EXAMPLE]          the page "in short" / an example from real life
//   > [!TIP] / [!NOTE] / [!WARNING]    callouts, as on GitHub
//   [text](other-page.md#anchor)       a link to another page of the guide (works on GitHub too)
//   <a class="btn" …>, <details>…      raw HTML is kept (buttons, folds)
// Front matter of a page: title, order (place in the menu, 1 = home page), icon (an mdi name), subtitle.
import * as mdi from "@mdi/js";
import { Lexer, Marked } from "marked";
import guide from "../../guide.config.mjs";

export const REPO = `https://github.com/juju35/${guide.repo}`;
export const RAW = `https://raw.githubusercontent.com/juju35/${guide.repo}/main`;
export const SITE = "https://juju35.github.io/homeassistant-projects/";
export const COFFEE = "https://buymeacoffee.com/julienstep9";
export const BASE = `/${guide.repo}/`;

export const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
export const pathOf = (name) => {
  const d = mdi[name];
  if (!d) throw new Error(`Unknown icon ${name}`);
  return d;
};
export const icon = (name, cls = "") =>
  `<svg class="${cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="${pathOf(name)}"/></svg>`;
const slugify = (s) =>
  s
    .toLowerCase()
    .replace(/<[^>]+>/g, "")
    .replace(/&[a-z]+;/g, "")
    .replace(/[^\p{L}\p{N}\s-]/gu, "")
    .trim()
    .replace(/\s+/g, "-");

function frontMatter(file, text) {
  const m = text.match(/^---\n([\s\S]*?)\n---\n/);
  if (!m) throw new Error(`${file}: missing front matter`);
  const data = {};
  for (const line of m[1].split("\n")) {
    const kv = line.match(/^(\w+):\s*(.*)$/);
    if (kv) data[kv[1]] = kv[2].replace(/^"(.*)"$/, "$1");
  }
  for (const key of ["title", "order", "icon", "subtitle"]) if (!data[key]) throw new Error(`${file}: no ${key}`);
  return { data, body: text.slice(m[0].length) };
}

const LABELS = { note: "Note", tip: "Tip", warning: "Warning", important: "Important", example: "Example", summary: "In short" };

function render(body) {
  const toc = [];
  const marked = new Marked({ gfm: true });
  marked.use({
    renderer: {
      heading({ tokens, depth }) {
        const html = this.parser.parseInline(tokens);
        const id = slugify(html);
        if (depth === 2) toc.push({ id, html });
        return `<h${depth} id="${id}">${html}<a class="hl" href="#${id}" aria-label="Link to this section">#</a></h${depth}>\n`;
      },
      image({ href, text }) {
        if (!href.startsWith("shot:")) return `<img src="${esc(href)}" alt="${esc(text)}" loading="lazy">`;
        const [name, width] = href.slice(5).split("|");
        const w = width ? ` width="${width}"` : "";
        const file = (dark) => (guide.shot ? guide.shot(name, dark) : dark ? `${name}-dark` : name);
        return (
          `<span class="shot has-dark">` +
          `<img class="shot-light" src="${RAW}/screenshots/${file(false)}.png" alt="${esc(text)}"${w} loading="lazy">` +
          `<img class="shot-dark" src="${RAW}/screenshots/${file(true)}.png" alt="${esc(text)}, dark theme"${w} loading="lazy">` +
          `</span>`
        );
      },
      blockquote({ tokens }) {
        const first = tokens[0];
        const m = first?.type === "paragraph" && first.raw.match(/^\[!(NOTE|TIP|WARNING|IMPORTANT|EXAMPLE|SUMMARY)\]\s*/);
        if (!m) return `<blockquote>${this.parser.parse(tokens)}</blockquote>\n`;
        first.raw = first.raw.slice(m[0].length);
        first.text = first.text.replace(/^\[!\w+\]\s*/, "");
        first.tokens = Lexer.lexInline(first.text);
        const kind = m[1].toLowerCase();
        return `<blockquote class="alert alert-${kind}"><p class="alert-title">${LABELS[kind]}</p>${this.parser.parse(tokens)}</blockquote>\n`;
      },
      table(token) {
        const head = token.header.map((c) => `<th>${this.parser.parseInline(c.tokens)}</th>`).join("");
        const labels = token.header.map((c) => esc(c.text));
        const rows = token.rows
          .map((r) => `<tr>${r.map((c, i) => `<td data-label="${labels[i]}">${this.parser.parseInline(c.tokens)}</td>`).join("")}</tr>`)
          .join("");
        return `<table class="stack"><thead><tr>${head}</tr></thead><tbody>${rows}</tbody></table>\n`;
      },
      code({ text, lang }) {
        return (
          `<div class="code-block"><pre><code class="language-${esc(lang || "text")}">${esc(text)}</code></pre>` +
          `<button class="icon-btn copy" type="button" aria-label="Copy" title="Copy">${icon("mdiContentCopy", "i-copy")}${icon("mdiCheck", "i-done")}</button></div>\n`
        );
      },
    },
  });
  return { html: marked.parse(body), toc };
}

const files = import.meta.glob("/content/*.md", { query: "?raw", import: "default", eager: true });

export const pages = Object.entries(files)
  .map(([path, text]) => {
    const file = path.split("/").pop();
    const { data, body } = frontMatter(file, text);
    const order = Number(data.order);
    const slug = order === 1 ? undefined : file.replace(/\.md$/, "");
    return { ...data, file, slug, href: slug ? `${BASE}${slug}.html` : BASE, order, body };
  })
  .sort((a, b) => a.order - b.order);

if (pages[0]?.order !== 1) throw new Error(`content/: no page with order: 1 (the home page) — found ${Object.keys(files).join(", ") || "nothing"}`);

// Renders a page; links written "page.md#anchor" point to that page of the guide.
export function renderPage(p) {
  const { html, toc } = render(p.body);
  const linked = html.replace(/href="([\w-]+)\.md(#[\w-]+)?"/g, (_, name, hash = "") => {
    const target = pages.find((q) => q.file === `${name}.md`);
    if (!target) throw new Error(`${p.file}: link to a missing page ${name}.md`);
    return `href="${target.href}${hash}"`;
  });
  return { html: linked, toc };
}

// The 90 px illustrated header, like the cards and the showcase site: three icons of the project on a hill.
export const scene = () => {
  const stars = [
    [740, 16, 1.3],
    [812, 34, 1],
    [880, 12, 1.2],
    [1010, 10, 1],
    [1110, 40, 1.1],
    [1186, 14, 1],
    [955, 30, 0.9],
  ];
  const [main, left, right] = guide.scene;
  return (
    `<svg class="illus-art" viewBox="0 0 1200 90" preserveAspectRatio="xMaxYMax slice" aria-hidden="true" focusable="false">` +
    stars.map(([x, y, r]) => `<circle class="star" cx="${x}" cy="${y}" r="${r}"/>`).join("") +
    `<circle class="sun" cx="1080" cy="22" r="11"/>` +
    `<path class="hill" d="M620 84 Q760 58 880 70 T1090 60 T1200 64 V84 Z"/>` +
    `<path class="ink side" transform="translate(858 48) scale(1.5)" d="${pathOf(left)}"/>` +
    `<path class="ink main" transform="translate(918 18) scale(2.75)" d="${pathOf(main)}"/>` +
    `<path class="ink side" transform="translate(1010 48) scale(1.5)" d="${pathOf(right)}"/>` +
    `<rect class="ground" x="0" y="84" width="1200" height="6"/></svg>`
  );
};
