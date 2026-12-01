// Check every order-three occupancy for 26 people and assign relative labels modulo three.
const pop = new Uint8Array(32768);
for (let i = 1; i < pop.length; i++) pop[i] = pop[i >> 1] + (i & 1);
const range = (n) => Array.from({ length: n }, (_, i) => i);
const pRound = [0, 0, 1, 1, 1, 2, 2, 2];
const permutations = [
  [0, 1, 2],
  [0, 2, 1],
  [1, 0, 2],
  [1, 2, 0],
  [2, 0, 1],
  [2, 1, 0],
];

function anchorLayouts() {
  const layouts = [];
  for (const qSmall of [0, 1]) {
    for (let code = 0; code < 3 ** 8; code++) {
      let k = code;
      const qRound = range(8).map(() => {
        const r = k % 3;
        k = Math.floor(k / 3);
        return r;
      });
      if (
        qRound.some(
          (v, i) => i && pRound[i] === pRound[i - 1] && v < qRound[i - 1],
        )
      )
        continue;
      if (
        range(3).some(
          (r) =>
            qRound.filter((s) => s === r).length !== (r === qSmall ? 2 : 3),
        )
      )
        continue;
      layouts.push({ qSmall, qRound });
    }
  }
  return layouts;
}

function localPatterns(count) {
  const found = [];
  function fill(t, remaining, row, doubles) {
    if (t === 5) {
      if (!remaining) found.push(row);
      return;
    }
    for (let v = 0; v <= Math.min(remaining, 2); v++)
      if (v < 2 || !doubles)
        fill(t + 1, remaining - v, [...row, v], doubles + (v === 2));
  }
  fill(0, count, [], 0);
  return found;
}
const patterns = range(4).map(localPatterns);

function rowDomain(pr, qr, qSmall, capacity) {
  const target = 2 - (pr === 0) - (qr === qSmall),
    options = [];
  const local = range(3).map((r) => patterns[3 - (pr === r) - (qr === r)]);
  for (const a of local[0])
    for (const b of local[1])
      for (const c of local[2]) {
        const v = [...a, ...b, ...c];
        let occ = 0,
          dbl = 0,
          small = 0,
          bad = 0,
          unequal = 0,
          lex = 0;
        for (let j = 0; j < 15; j++) {
          if (v[j]) occ |= 1 << j;
          if (v[j] === 2) dbl |= 1 << j;
          if (capacity[j] === 3) small += v[j];
          if (j % 5 !== 4 && v[j] !== v[j + 1]) {
            unequal |= 1 << j;
            if (v[j] < v[j + 1]) bad |= 1 << j;
          }
          lex = 3 * lex + v[j];
        }
        if (pop[dbl] === 1 && small === target)
          options.push({ v, occ, dbl, bad, unequal, lex, pr, qr });
      }
  return options;
}

function cross(a, b) {
  return (
    pop[a.occ & b.occ] +
    pop[a.dbl & b.occ] +
    pop[a.occ & b.dbl] +
    pop[a.dbl & b.dbl]
  );
}

function phases(row) {
  if (row.phases) return row.phases;
  const loc = range(3).map((r) => {
    const cells = [];
    if (row.pr === r) cells.push(5);
    if (row.qr === r) cells.push(6);
    for (let t = 0; t < 5; t++)
      for (let k = 0; k < row.v[5 * r + t]; k++) cells.push(t);
    const assignments = permutations
      .map((p) => p.map((i) => cells[i]))
      .filter((a) => row.pr !== r || a[0] === 5);
    return [...new Map(assignments.map((a) => [a.join(""), a])).values()];
  });
  row.phases = [];
  for (const a of loc[0])
    for (const b of loc[1]) for (const c of loc[2]) row.phases.push([a, b, c]);
  return row.phases;
}

function fit(a, b) {
  let mask = 0;
  for (let r = 0; r < 3; r++)
    for (let x = 0; x < 3; x++)
      for (let y = 0; y < 3; y++) {
        if (a[r][x] !== b[r][y]) continue;
        const d = 1 << ((3 + y - x) % 3);
        if (mask & d) return false;
        mask |= d;
      }
  return mask === 7;
}

function choosePhases(rows) {
  function visit(domains, chosen) {
    if (!domains.length) return chosen;
    domains.sort((a, b) => a.options.length - b.options.length);
    const [here, ...rest] = domains;
    for (const option of here.options) {
      const allowed = rest.map((d) => ({
        i: d.i,
        options: d.options.filter((o) => fit(option, o)),
      }));
      if (allowed.every((d) => d.options.length)) {
        const out = visit(allowed, [...chosen, [here.i, option]]);
        if (out) return out;
      }
    }
  }
  return visit(
    rows.map((row, i) => ({ i, options: phases(row) })),
    [],
  );
}

function witness(labels, order) {
  const rounds = [];
  for (let shift = 0; shift < 3; shift++)
    for (let r = 0; r < 3; r++) {
      const tables = range(7).map(() => []);
      tables[5].push(25);
      tables[6].push(26);
      for (const [i, track] of labels)
        for (let x = 0; x < 3; x++)
          tables[track[r][x]].push(3 * order[i] + 1 + ((x + shift) % 3));
      rounds.push(tables);
    }
  const seen = new Set();
  for (const rd of rounds) {
    if (
      rd
        .map((t) => t.length)
        .sort()
        .join() !== "3,3,4,4,4,4,4" ||
      new Set(rd.flat()).size !== 26
    )
      throw Error("bad round");
    for (const t of rd)
      for (let i = 0; i < t.length; i++)
        for (let j = 0; j < i; j++) {
          const key = [t[i], t[j]].sort((a, b) => a - b).join("-");
          if (seen.has(key)) throw Error("repeated pair " + key);
          seen.add(key);
        }
  }
  if (seen.size !== 324 || seen.has("25-26")) throw Error("bad leave");
  console.log(
    JSON.stringify({
      players: 26,
      tables: 7,
      rounds,
      construction: "Three sets of three cyclic rounds with one absent pair.",
    }),
  );
}

function search(layout, limit) {
  const { qSmall, qRound } = layout;
  const capacity = range(15).map((j) => {
    const r = Math.floor(j / 5);
    return j % 5 < 2 - (r === 0) - (r === qSmall) ? 3 : 4;
  });
  const cache = new Map();
  const orig = range(8).map((i) => {
    const key = 3 * pRound[i] + qRound[i];
    if (!cache.has(key))
      cache.set(key, rowDomain(pRound[i], qRound[i], qSmall, capacity));
    return cache.get(key);
  });
  const order = range(8).sort(
    (a, b) => orig[a].length - orig[b].length || a - b,
  );
  const domains = order.map((i) => orig[i]);
  const need = order.map((i) =>
    order.map((j) => 3 - (pRound[i] === pRound[j]) - (qRound[i] === qRound[j])),
  );
  let equal = 0,
    nodes = 0,
    full = 0,
    deepest = 0,
    success = false;
  for (let t = 0; t < 14; t++)
    if (t % 5 !== 4 && capacity[t] === capacity[t + 1]) equal |= 1 << t;
  const left = [...capacity],
    chosen = [];
  const lookup = new Map(domains[7].map((o) => [o.lex, o]));
  function visit(available, eq) {
    const depth = chosen.length;
    if (limit && nodes >= limit) return;
    nodes++;
    deepest = Math.max(deepest, depth);
    if (depth === 7) {
      let key = 0;
      for (const v of left) {
        if (v > 2) return;
        key = key * 3 + v;
      }
      const row = lookup.get(key);
      if (
        !row ||
        row.bad & eq ||
        chosen.some((o, i) => cross(o, row) !== need[i][7])
      )
        return;
      full++;
      const solution = choosePhases([...chosen, row]);
      if (solution) {
        witness(solution, order);
        success = true;
      }
      return;
    }
    for (const row of available[0]) {
      if (
        row.bad & eq ||
        row.v.some((v, t) => v > left[t] || left[t] - v > 2 * (7 - depth))
      )
        continue;
      if (
        depth &&
        domains[depth] === domains[depth - 1] &&
        row.lex > chosen[depth - 1].lex
      )
        continue;
      const next = [];
      let ok = true;
      for (let j = 1; j < available.length; j++) {
        const filtered = available[j].filter(
          (other) => cross(other, row) === need[depth][depth + j],
        );
        if (!filtered.length) {
          ok = false;
          break;
        }
        next.push(filtered);
      }
      if (!ok) continue;
      for (let t = 0; t < 15; t++) left[t] -= row.v[t];
      chosen.push(row);
      visit(next, eq & ~row.unequal);
      chosen.pop();
      for (let t = 0; t < 15; t++) left[t] += row.v[t];
      if (success || (limit && nodes >= limit)) return;
    }
  }
  visit(domains.slice(0, 7), equal);
  return {
    nodes,
    full,
    deepest,
    success,
    exhausted: !success && (!limit || nodes < limit),
  };
}

const layouts = anchorLayouts();
if (process.argv[2] === undefined || process.argv[2] === "all") {
  const total = { cases: 0, nodes: 0, full: 0 };
  for (const [i, layout] of layouts.entries()) {
    const result = search(layout, 0);
    total.cases++;
    total.nodes += result.nodes;
    total.full += result.full;
    if (result.success) {
      console.log("FOUND", i, total);
      break;
    }
  }
  console.log(total);
} else if (process.argv[2] === "list")
  console.log(layouts.map((l, i) => [i, l.qSmall, l.qRound.join("")]));
else {
  const which = Number(process.argv[2] ?? 0),
    n = Number(process.argv[3] ?? 100000);
  const start = Date.now();
  console.log(
    which,
    layouts[which],
    search(layouts[which], n),
    (Date.now() - start) / 1000,
  );
}
