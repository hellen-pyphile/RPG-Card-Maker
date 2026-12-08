// Pipeline de execução única (Node.js).
// Lê o pacote pf2e-database e gera ../data/classes.json e ../data/archetypes.json,
// que o núcleo Python consome. Uso:  npm install && npm run extract
//
// Opção: --feats-dataset=<nome>  força o nome do dataset de feats (padrão: tenta "feats", depois "feat").

import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT_DIR = path.resolve(HERE, "..", "data");
const FEATS_CANDIDATES = ["feats", "feat"];

// ---------- limpeza de texto ----------

// Remove HTML e os "enrichers" do Foundry: @UUID[...]{Rótulo} -> Rótulo, [[/r 1d6]]{rótulo} -> rótulo.
export function cleanText(html) {
  if (typeof html !== "string") return "";
  return html
    .replace(/<br\s*\/?>/gi, "\n")
    .replace(/<\/(p|li|h\d|tr)>/gi, "\n")
    .replace(/\[\[(?:[^\[\]]|\[[^\]]*\])*\]\](?:\{([^}]*)\})?/g, (_, label) => label ?? "")
    .replace(/@\w+\[[^\]]*\](?:\{([^}]*)\})?/g, (_, label) => label ?? "")
    .replace(/<[^>]+>/g, "")
    .replace(/&nbsp;/g, " ")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&amp;/g, "&")
    .replace(/[ \t]+\n/g, "\n")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

// ---------- leitura tolerante do formato do item ----------
// Versões diferentes do pf2e-database usam `data` ou `system` e guardam a fonte em lugares diferentes.

const systemOf = (item) => item?.system ?? item?.data ?? {};
const toArray = (value) => (Array.isArray(value) ? value : value ? [value] : []);

function sourceOf(system) {
  return system.publication?.title ?? system.source?.value ?? "";
}

function traitsOf(system) {
  return toArray(system.traits?.value).map((t) => String(t).toLowerCase());
}

// ---------- normalização ----------

export function normalizeClass(item) {
  const system = systemOf(item);
  return {
    name: item.name,
    hp: Number.isFinite(system.hp) ? system.hp : null,
    key_ability: toArray(system.keyAbility?.value ?? system.keyAbility).map((a) => String(a).toUpperCase()),
    source: sourceOf(system),
    rarity: system.traits?.rarity ?? "common",
    description: cleanText(system.description?.value),
  };
}

// Não existe dataset de arquétipos separado: um arquétipo é identificado pelo feat "<Nome> Dedication".
export function isDedication(item) {
  const type = item?.type;
  return (type === undefined || type === "feat") && traitsOf(systemOf(item)).includes("dedication");
}

export function normalizeArchetype(item) {
  const system = systemOf(item);
  const level = system.level?.value;
  return {
    name: item.name.replace(/\s+Dedication$/i, "").trim(),
    level: Number.isFinite(level) ? level : null,
    source: sourceOf(system),
    rarity: system.traits?.rarity ?? "common",
    dedication_feat: item.name,
    description: cleanText(system.description?.value),
  };
}

const byName = (a, b) => a.name.localeCompare(b.name, "en");

function uniqueByName(entries) {
  const seen = new Map();
  for (const entry of entries) {
    const key = entry.name.toLowerCase();
    if (!seen.has(key)) seen.set(key, entry);
  }
  return [...seen.values()];
}

// ---------- extração ----------

export async function buildData(getDataSet, { featsDatasets = FEATS_CANDIDATES } = {}) {
  const classSet = await getDataSet("classes");
  const classes = Object.values(classSet ?? {})
    .filter((item) => item?.type === "class" && item.name)
    .map(normalizeClass)
    .sort(byName);
  if (classes.length === 0) {
    throw new Error('O dataset "classes" voltou vazio. Confira o nome do dataset na documentação do pf2e-database.');
  }

  let archetypes = [];
  let usedDataset = null;
  for (const dataset of featsDatasets) {
    const featSet = await getDataSet(dataset);
    const found = Object.values(featSet ?? {})
      .filter((item) => item?.name && isDedication(item))
      .map(normalizeArchetype);
    if (found.length > 0) {
      archetypes = uniqueByName(found).sort(byName);
      usedDataset = dataset;
      break;
    }
  }
  if (archetypes.length === 0) {
    throw new Error(
      `Nenhum feat "Dedication" encontrado nos datasets: ${featsDatasets.join(", ")}. ` +
        "Use --feats-dataset=<nome> com um dataset de feats válido do pf2e-database."
    );
  }

  return { classes, archetypes, featsDataset: usedDataset };
}

async function main() {
  const { getDataSet } = await import("pf2e-database");
  const arg = process.argv.find((a) => a.startsWith("--feats-dataset="));
  const featsDatasets = arg ? [arg.split("=")[1]] : FEATS_CANDIDATES;

  const { classes, archetypes, featsDataset } = await buildData(getDataSet, { featsDatasets });

  await mkdir(OUT_DIR, { recursive: true });
  await writeFile(path.join(OUT_DIR, "classes.json"), JSON.stringify(classes, null, 2) + "\n", "utf8");
  await writeFile(path.join(OUT_DIR, "archetypes.json"), JSON.stringify(archetypes, null, 2) + "\n", "utf8");

  console.log(`${classes.length} classes -> data/classes.json`);
  console.log(`${archetypes.length} archetypes (dataset "${featsDataset}") -> data/archetypes.json`);
}

// Só executa quando chamado direto (`node extract.js`); importar o arquivo para testes não dispara nada.
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((error) => {
    console.error("Falha na extração:", error.message);
    process.exit(1);
  });
}
