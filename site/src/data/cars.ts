// SPDX-License-Identifier: GPL-3.0-or-later
//
// Supported cars, built at build time from the data the app ships (module lists,
// brand code packs, OBDb manufacturer values), the same way the app's
// Help → Supported cars does. Never written by hand.
import { readdirSync, readFileSync } from "node:fs";
import { repoRoot } from "./site";

const dataDir = repoRoot + "src/core/data/";
const json = (path: string) => JSON.parse(readFileSync(dataDir + path, "utf8"));

export interface Brand {
  id: string;
  label: string;
  makes: string[];
  modules: number;
  modulesConfirmed: number;
  codes: number;
  /** Models with manufacturer values, by make (OBDb). */
  models: Record<string, string[]>;
  /** Whether it lists modules beyond the standard OBD-II addresses. */
  beyondStandard: boolean;
}

interface Vehicles { id: string; label: string; makes: string[]; modules: { tx: string; verified?: boolean }[] }

/** The ISO 15765-4 addresses every CAN car has (7E0-7E7): a profile with only these
 *  knows nothing beyond the standard yet. */
const standardAddress = (tx: string) => /^7E[0-7]$/i.test(tx);

const packs = new Map<string, number>();
// <id>.json is a pack or a profile; <id>_<lang>.json is a translation (ids have no "_").
const isMain = (file: string) => file.endsWith(".json") && !file.includes("_");

for (const file of readdirSync(dataDir + "dtc/brands")) {
  if (!isMain(file)) continue;
  const pack = json("dtc/brands/" + file);
  // Distinct codes: a code the pack explains for two modules ("B1040@airbag") counts once.
  packs.set(pack.brand, new Set(Object.keys(pack.codes).map((k) => k.split("@")[0])).size);
}

const obdbModels: { make: string; model: string }[] = [];
for (const file of readdirSync(dataDir + "obdb")) {
  if (file.endsWith(".json")) obdbModels.push(...json("obdb/" + file).models);
}

const all: Brand[] = readdirSync(dataDir + "vehicles")
  .filter(isMain)
  .map((f) => json("vehicles/" + f) as Vehicles)
  .map((v) => {
    const models: Record<string, string[]> = {};
    for (const m of obdbModels) {
      if (!v.makes.includes(m.make)) continue;
      (models[m.make] ??= []).push(m.model);
    }
    for (const list of Object.values(models)) list.sort((a, b) => a.localeCompare(b, "en", { numeric: true }));
    return {
      id: v.id, label: v.label, makes: v.makes,
      modules: v.modules.length, modulesConfirmed: v.modules.filter((m) => m.verified).length,
      codes: packs.get(v.id) ?? 0, models,
      beyondStandard: v.modules.some((m) => !standardAddress(m.tx)),
    };
  });

/** Brands Obdaryn knows more about than the standard, alphabetically: a code pack,
 *  modules beyond the standard addresses, or manufacturer values. A profile that so
 *  far lists only the standard addresses (Suzuki, until its pack lands) isn't one. */
export const brands = all
  .filter((b) => b.id !== "generic" && (b.codes > 0 || b.beyondStandard || Object.keys(b.models).length > 0))
  .sort((a, b) => a.label.localeCompare(b.label));
/** The standard module list every other car gets. */
export const generic = all.find((b) => b.id === "generic")!;
export const brandCodeTotal = brands.reduce((n, b) => n + b.codes, 0);
export const modelCount = obdbModels.length;
