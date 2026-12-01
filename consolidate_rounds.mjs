// Redistribute one entire table in each retained round. Check all consistent choices.
import { readFileSync, writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
export function consolidate(item, count, sizes) {
  const n = item.players,
    oldQ = item.tables,
    q = oldQ - 1,
    original = item.rounds;
  if (
    !Array.isArray(original) ||
    !Number.isInteger(count) ||
    count < 1 ||
    count > original.length ||
    q < 1
  )
    throw Error(
      "Use an expanded source seating and a valid number of retained rounds.",
    );
  const profile =
    sizes ??
    Array.from({ length: q }, (_, i) => Math.floor(n / q) + Number(i < n % q));
  if (
    !Array.isArray(profile) ||
    profile.length !== q ||
    profile.some((k) => !Number.isSafeInteger(k) || k < 1) ||
    profile.reduce((a, b) => a + b, 0) !== n
  )
    throw Error("The target table sizes must partition the roster.");
  const large = Math.max(...profile),
    signature = [...profile].sort((a, b) => a - b).join(",");
  const key = (a, b) => Math.min(a, b) * (n + 1) + Math.max(a, b);
  const oldTable = new Int32Array((n + 1) ** 2).fill(-1);
  for (const [r, rd] of original.entries()) {
    if (
      rd.length !== oldQ ||
      rd.flat().length !== n ||
      new Set(rd.flat()).size !== n
    )
      throw Error("Invalid source roster.");
    rd.forEach((g, t) => {
      for (let i = 0; i < g.length; i++)
        for (let j = 0; j < i; j++) {
          const e = key(g[i], g[j]);
          if (oldTable[e] >= 0) throw Error("Repeated input pair.");
          oldTable[e] = oldQ * r + t;
        }
    });
  }
  const stats = { cases: 0, choices: 0, nodes: 0, depth: 0 };

  function candidates(r, kept) {
    const rd = original[r],
      options = [];
    for (let t = 0; t < oldQ; t++) {
      const donors = rd[t],
        groups = rd.map((g) => [...g]),
        targets = [];
      const needs = new Int16Array(original.length).fill(-1);
      needs[r] = t;
      function place(i, required, created) {
        if (i === donors.length) {
          if (
            groups
              .filter((_, j) => j !== t)
              .map((g) => g.length)
              .sort((a, b) => a - b)
              .join(",") !== signature
          )
            return;
          options.push({
            r,
            t,
            targets: [...targets],
            required,
            created: new Set(created),
          });
          return;
        }
        const p = donors[i];
        for (let j = 0; j < oldQ; j++) {
          if (j === t || groups[j].length >= large) continue;
          const next = required.slice(),
            gains = [];
          let feasible = true;
          for (const other of groups[j]) {
            const e = key(p, other),
              code = oldTable[e];
            gains.push(e);
            if (code < 0) continue;
            const prev = Math.floor(code / oldQ),
              table = code % oldQ;
            if (!kept.has(prev)) continue;
            if (next[prev] >= 0 && next[prev] !== table) {
              feasible = false;
              break;
            }
            next[prev] = table;
          }
          if (!feasible) continue;
          groups[j].push(p);
          targets.push(j);
          place(i + 1, next, created.concat(gains));
          targets.pop();
          groups[j].pop();
        }
      }
      place(0, needs, []);
    }
    stats.choices += options.length;
    return options;
  }
  function search(kept) {
    stats.cases++;
    const active = new Set(kept);
    function compatible(a, b) {
      for (const r of kept)
        if (
          a.required[r] >= 0 &&
          b.required[r] >= 0 &&
          a.required[r] !== b.required[r]
        )
          return false;
      for (const pair of a.created) if (b.created.has(pair)) return false;
      return true;
    }
    function visit(rest, chosen) {
      stats.depth = Math.max(stats.depth, chosen.length);
      if (!rest.length) return chosen;
      stats.nodes++;
      rest.sort((a, b) => a.length - b.length);
      for (const a of rest[0]) {
        const next = rest
          .slice(1)
          .map((d) => d.filter((b) => compatible(a, b)));
        if (next.some((d) => !d.length)) continue;
        const result = visit(next, [...chosen, a]);
        if (result) return result;
      }
      return null;
    }
    const win = visit(
      kept.map((r) => candidates(r, active)),
      [],
    );
    if (!win) return;
    const rounds = win
      .sort((a, b) => a.r - b.r)
      .map((a) => {
        const rd = original[a.r].map((g) => [...g]);
        for (let i = 0; i < rd[a.t].length; i++)
          rd[a.targets[i]].push(rd[a.t][i]);
        return rd.filter((g, j) => j !== a.t);
      });
    return {
      players: n,
      tables: q,
      rounds,
      ...(sizes ? { tableSizes: profile } : {}),
      construction:
        "One source table per retained round redistributed among the other tables.",
    };
  }
  function choose(at, kept) {
    if (kept.length === count) return search(kept);
    for (let r = at; r <= original.length - count + kept.length; r++) {
      const win = choose(r + 1, [...kept, r]);
      if (win) return win;
    }
  }
  const result = choose(0, []);
  return { result, stats };
}
if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(process.argv[1]).href
) {
  const [input, countArg, output, profileFile] = process.argv.slice(2);
  const item = JSON.parse(readFileSync(input, "utf8"));
  const sizes = profileFile
    ? JSON.parse(readFileSync(profileFile, "utf8")).tableSizes
    : undefined;
  const { result, stats } = consolidate(item, Number(countArg), sizes);
  if (result && output) writeFileSync(output, JSON.stringify(result) + "\n");
  console.log(JSON.stringify({ ...stats, solved: Boolean(result) }));
}
