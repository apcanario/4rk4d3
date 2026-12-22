// Token file to CSS custom properties, and the check that a committed CSS file is that.
// One file, Node alone: copy it into a repo and run it in `npm test`.
//   node check.mjs [design/tokens.json] [tokens.css]            fails on drift, exit 1
//   node check.mjs [design/tokens.json] [tokens.css] --write    builds the CSS file
// build.mjs of the toolkit prints with render() below, so the two cannot disagree.
import { mkdirSync, readFileSync, realpathSync, writeFileSync } from "node:fs";
import { dirname } from "node:path";
import { fileURLToPath } from "node:url";

const NS = "com.apcanario.toolkit";
const REF = /\{([^{}]+)\}/g;
const NUM = "-?(?:\\d+\\.?\\d*|\\.\\d+)";

const leafOf = (ref) => ref.split(".").at(-1);
const spelled = (token) => token.$extensions?.[NS]?.css;
const usesRef = (value) => typeof value === "string" ? /\{[^{}]+\}/.test(value)
  : value !== null && typeof value === "object" && Object.values(value).some(usesRef);

// ---------- $value to CSS text, for a token with no stored spelling ----------

const channel = (c) => Math.round(Math.max(0, Math.min(1, c)) * 255);
const hex2 = (n) => n.toString(16).padStart(2, "0");

function colour(value) {
  if (value?.colorSpace !== "srgb" || !value.components?.every((c) => typeof c === "number")) {
    throw new Error("only srgb colours with number components are read");
  }
  const rgb = value.components.map(channel), alpha = value.alpha ?? 1;
  return alpha === 1 ? `#${rgb.map(hex2).join("")}` : `rgba(${rgb.join(", ")}, ${alpha})`;
}

const length = (v) => (v === undefined ? v : typeof v === "object" ? `${v.value}${v.unit ?? ""}` : `${v}`);

function shadow(value) {
  if (Array.isArray(value)) return value.map(shadow).join(", ");
  if (typeof value !== "object") return `${value}`;
  const [x, y, blur, spread] = ["offsetX", "offsetY", "blur", "spread"].map((k) => length(value[k]));
  const c = value.color;
  let paint = "#000000";
  if (typeof c === "string") paint = c;
  else if (c) {
    const percent = c.components.map((n) => `${Number((n * 100).toPrecision(5))}%`).join(" ");
    paint = `rgb(${percent}${(c.alpha ?? 1) < 1 ? ` / ${c.alpha}` : ""})`;
  }
  return `${value.inset ? "inset " : ""}${x ?? 0} ${y ?? 0} ${blur ?? 0} ${spread ? `${spread} ` : ""}${paint}`;
}

function seconds(value) {
  const n = parseFloat(value.value);
  const s = Number((value.unit === "s" ? n : n / 1000).toPrecision(15));
  const [digits, exponent] = `${s}`.split("e-");
  return `${s.toFixed((digits.split(".")[1] ?? "").length + Number(exponent ?? 0))}s`;
}

function quoteFamily(name) {
  let out = name.trim();
  if (/^(".*"|'.*')$/s.test(out)) return out;
  out = out.replace(/'/g, "\\'");
  return /\s/.test(out) ? `'${out}'` : out;
}

function plain(name, type, value) {
  if (type === "color") return typeof value === "string" ? value : colour(value);
  if (type === "dimension") return length(value);
  if (type === "duration" && typeof value === "object") return seconds(value);
  if (type === "fontFamily") return [value].flat().flatMap((f) => f.split(",")).map(quoteFamily).join(", ");
  if (type === "shadow") return shadow(value);
  if (value !== null && typeof value === "object") throw new Error(`--${name}: no CSS for this $value of type ${type}`);
  return `${value}`;
}

// ---------- the file ----------

/** [{name, key, type, value, token}] in tree order. */
function flatten(tree) {
  const out = [];
  for (const [tier, group] of Object.entries(tree)) {
    if (tier.startsWith("$")) continue;
    for (const [name, token] of Object.entries(group)) {
      if (name.startsWith("$")) continue;
      if (token?.$value === undefined) throw new Error(`${tier}.${name}: not a token (no $value)`);
      out.push({ name, key: `${tier}.${name}`, type: token.$type ?? group.$type, value: token.$value, token });
    }
  }
  return out;
}

/** An alias prints after what it points at: the order Style Dictionary 5 gives (outputReferences). */
function byReference(all) {
  const targets = (row) => [...JSON.stringify(row.value).matchAll(REF)].map((m) => {
    const found = all.get(m[1]);
    if (!found) throw new Error(`${row.key}: alias ${m[1]} does not resolve`);
    return found;
  });
  return function order(a, b) {
    if (a === undefined) return -1;
    if (b === undefined) return 1;
    const aRefs = usesRef(a.value) ? targets(a) : null, bRefs = usesRef(b.value) ? targets(b) : null;
    if (aRefs && bRefs) {
      if (aRefs.some((r) => r.name === b.name)) return 1;
      if (bRefs.some((r) => r.name === a.name)) return -1;
      return order(aRefs[0], bRefs[0]);
    }
    return aRefs ? 1 : bRefs ? -1 : 0;
  };
}

function declaration(row, stock) {
  const { name, type, value, token } = row;
  let text;
  if (usesRef(value)) {
    if (typeof value !== "string") throw new Error(`${row.key}: an alias inside a $value object is not supported`);
    text = value.replace(REF, (_, ref) => `var(--${leafOf(ref)})`);
  } else {
    text = (stock ? undefined : spelled(token)) ?? plain(name, type, value);
  }
  return `--${name}: ${text};`;
}

function note(line, comment, indent) {
  if (!comment) return line;
  const lines = comment.split("\n");
  if (lines.length === 1) return `${line} /** ${comment} */`;
  return `${indent}/**\n${lines.map((l) => `${indent} * ${l}\n`).join("")}${indent} */\n${line}`;
}

/** The CSS of a token file. `stock` leaves out the stored spellings. */
export function render(doc, { stock = false } = {}) {
  const ext = doc.$extensions[NS];
  const base = doc.sets[ext.base ?? "light"]; // the set of :root
  let out = "";
  for (const target of ext.targets) {
    const own = doc.sets[target.set];
    if (!own) throw new Error(`target names a missing set: ${target.set}`);
    const tree = { ...base };
    for (const [tier, group] of Object.entries(own)) tree[tier] = { ...tree[tier], ...group };
    const all = flatten(tree);
    const shown = all.filter((row) => Object.hasOwn(own[row.key.split(".")[0]] ?? {}, row.name));
    if (!shown.length) continue;
    shown.sort(byReference(new Map(all.map((row) => [row.key, row]))));
    const selectors = [...target.at, target.selector];
    const indent = "  ".repeat(selectors.length);
    let block = shown.map((row) => note(`${indent}${declaration(row, stock)}`, row.token.$description, indent)).join("\n");
    for (let i = selectors.length - 1; i >= 0; i--) {
      const pad = "  ".repeat(i);
      block = `${pad}${selectors[i]} {\n${block}\n${pad}}`;
    }
    out += `${block}\n`;
  }
  return out;
}

// ---------- does the stored spelling say what $value says ----------

/** [r, g, b, a] in 0..255 and 0..1, or null. */
function readColour(css) {
  const hex = /^#([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})$/i.exec(css)?.[1];
  if (hex) {
    const h = hex.length < 6 ? [...hex].map((c) => c + c).join("") : hex;
    const [r, g, b, a = 255] = h.match(/../g).map((p) => parseInt(p, 16));
    return [r, g, b, a / 255];
  }
  const m = new RegExp(`^rgba?\\(\\s*(${NUM})[\\s,]+(${NUM})[\\s,]+(${NUM})(?:\\s*[,/]\\s*(${NUM}%?))?\\s*\\)$`, "i").exec(css);
  if (!m) return null;
  const a = m[4] ?? "1";
  return [+m[1], +m[2], +m[3], a.endsWith("%") ? parseFloat(a) / 100 : +a];
}

function sameColour(value, css) {
  const read = readColour(css);
  return read !== null && value?.colorSpace === "srgb"
    && value.components.every((c, i) => Math.abs(c * 255 - read[i]) <= 0.5 + 1e-9)
    && Math.abs((value.alpha ?? 1) - read[3]) <= 0.5 / 255;
}

function readLength(css) {
  if (css === "0") return { value: 0, unit: "px" };
  const m = new RegExp(`^(${NUM})(px|rem)$`).exec(css);
  return m ? { value: +m[1], unit: m[2] } : null;
}

const sameLength = (value, css) => {
  const read = readLength(css);
  return read !== null && read.value === value.value && (read.unit === value.unit || read.value === 0);
};

/** Split on `sep` outside quotes and brackets. */
function split(text, sep) {
  const parts = [""];
  let depth = 0, quote = "";
  for (const c of text) {
    if (quote) quote = c === quote ? "" : quote;
    else if (c === '"' || c === "'") quote = c;
    else if (c === "(") depth++;
    else if (c === ")") depth--;
    else if (c === sep && depth === 0) { parts.push(""); continue; }
    parts[parts.length - 1] += c;
  }
  return parts.map((p) => p.trim()).filter(Boolean);
}

function sameShadow(value, css) {
  let words = split(css, " ");
  const inset = words.includes("inset");
  words = words.filter((w) => w !== "inset");
  const colours = words.filter((w) => readColour(w)), sizes = words.filter((w) => !readColour(w));
  while (sizes.length >= 2 && sizes.length < 4) sizes.push("0");
  return inset === Boolean(value.inset) && colours.length === 1 && sizes.length === 4 && sameColour(value.color, colours[0])
    && ["offsetX", "offsetY", "blur", "spread"].every((k, i) => sameLength(value[k], sizes[i]));
}

const unquote = (name) => name.replace(/^(["'])(.*)\1$/s, "$2");

const SAME = {
  color: sameColour,
  dimension: sameLength,
  duration: (value, css) => {
    const m = new RegExp(`^(${NUM})(ms|s)$`).exec(css);
    const ms = (n, unit) => (unit === "s" ? n * 1000 : n);
    return m !== null && Math.abs(ms(+m[1], m[2]) - ms(value.value, value.unit)) < 1e-9;
  },
  fontFamily: (value, css) => JSON.stringify(split(css, ",").map(unquote)) === JSON.stringify([value].flat()),
  fontWeight: (value, css) => new RegExp(`^${NUM}$`).test(css) && +css === value,
  number: (value, css) => new RegExp(`^${NUM}$`).test(css) && +css === value,
  shadow: sameShadow,
  string: (value, css) => css === value,
};

/** One line per token, in any set, whose $value and spelling (or hex) do not say the same. */
export function findings(doc) {
  const out = [];
  for (const [set, tree] of Object.entries(doc.sets)) {
    for (const { key, type, value, token } of flatten(tree)) {
      const where = `${set}: ${key}`, css = spelled(token);
      if (usesRef(value)) {
        const want = typeof value === "string" ? value.replace(REF, (_, ref) => `var(--${leafOf(ref)})`) : null;
        if (css !== undefined && css.replace(/\s+/g, "") !== want?.replace(/\s+/g, "")) {
          out.push(`${where}: $value is ${JSON.stringify(value)}, the css spelling is '${css}'`);
        }
        continue;
      }
      if (type === "color" && value?.hex !== undefined && !sameColour({ ...value, alpha: 1 }, value.hex)) {
        out.push(`${where}: $value.hex ${value.hex} is not the colour of $value.components ${JSON.stringify(value.components)}`);
      }
      if (css === undefined) continue;
      if (!SAME[type]) out.push(`${where}: no rule to compare a spelling of type ${type}`);
      else if (!SAME[type](value, css)) out.push(`${where}: css spelling '${css}' does not say $value ${JSON.stringify(value)}`);
    }
  }
  return out;
}

// ---------- command ----------

function firstDifference(have, want) {
  const a = have.split("\n"), b = want.split("\n");
  const i = b.findIndex((line, n) => line !== a[n]);
  const at = i < 0 ? b.length : i;
  return `line ${at + 1}: the file has ${JSON.stringify(a[at] ?? null)}, the token file gives ${JSON.stringify(b[at] ?? null)}`;
}

export function main(args) {
  const [input = "design/tokens.json", output = "tokens.css"] = args.filter((a) => a !== "--write");
  const write = args.includes("--write");
  try {
    const doc = JSON.parse(readFileSync(input, "utf8"));
    const out = findings(doc);
    const want = render(doc);
    if (write && !out.length) {
      mkdirSync(dirname(output), { recursive: true });
      writeFileSync(output, want);
    } else if (!write) {
      const have = readFileSync(output, "utf8").replace(/\r\n/g, "\n");
      if (have !== want) out.push(`${output} is not what ${input} gives (${firstDifference(have, want)}). Build it again.`);
    }
    if (out.length) {
      console.error(`tokens FAILED\n  ${out.join("\n  ")}`);
      return 1;
    }
    console.log(`tokens ok: ${output} ${write ? "written from" : "is"} ${input}`);
    return 0;
  } catch (e) {
    console.error(`tokens FAILED\n  ${e.message}`);
    return 1;
  }
}

if (process.argv[1] && realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  process.exitCode = main(process.argv.slice(2));
}
