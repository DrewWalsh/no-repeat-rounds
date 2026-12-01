// Exchange two people's itineraries in any subset of rounds and count every repeated meeting.
// Usage: node switch_walk.mjs candidate.json steps ceiling seed [best-output.json]
import { readFileSync, writeFileSync } from "node:fs";

const [input, stepsArg, ceilingArg, seedArg, output] = process.argv.slice(2);
const item = JSON.parse(readFileSync(input, "utf8"));
const n = item.players,
  q = item.tables,
  r = item.rounds.length;
if (!Array.isArray(item.rounds) || r > 13)
  throw Error("Use an expanded seating with at most thirteen rounds.");
const limit = 1 << r,
  full = limit - 1;
const small = Math.floor(n / q),
  big = n % q;
const original = item.rounds.map((tables) => {
  const row = new Int16Array(n).fill(-1);
  if (
    tables.length !== q ||
    tables.filter((t) => t.length === small + 1).length !== big
  )
    throw Error("Wrong table counts.");
  tables.forEach((table, t) => {
    if (table.length < small || table.length > small + 1)
      throw Error("Wrong table size.");
    for (const p of table) {
      if (!Number.isInteger(p) || p < 1 || p > n || row[p - 1] !== -1)
        throw Error("Invalid roster.");
      row[p - 1] = t;
    }
  });
  if (row.includes(-1)) throw Error("Missing person.");
  return row;
});
let state = Number(seedArg ?? 1) >>> 0 || 1;
function random() {
  state ^= state << 13;
  state ^= state >>> 17;
  state ^= state << 5;
  return (state >>> 0) / 4294967296;
}
const index = (bit) => 31 - Math.clz32(bit);
const weight = new Uint8Array(limit);
for (let i = 1; i < limit; i++) weight[i] = weight[i >> 1] + (i & 1);
const salts = Array.from({ length: r }, () =>
  Array.from({ length: n }, () =>
    Int32Array.from({ length: q }, () => (random() * 4294967296) | 0),
  ),
);
const clone = (rows) => rows.map((row) => row.slice());
function describe(rows) {
  const meets = Array.from({ length: n }, () => new Uint16Array(n));
  let total = 0,
    hash = 0;
  for (let k = 0; k < r; k++) {
    for (let p = 0; p < n; p++) {
      hash ^= salts[k][p][rows[k][p]];
      for (let j = 0; j < p; j++) {
        if (rows[k][p] !== rows[k][j]) continue;
        if (meets[p][j]) total++;
        meets[p][j] |= 1 << k;
        meets[j][p] |= 1 << k;
      }
    }
  }
  return { meets, total, hash };
}
function move(rows, candidate) {
  for (let bits = candidate.swap; bits; bits &= bits - 1) {
    const row = rows[index(bits & -bits)],
      { x, y } = candidate;
    [row[x], row[y]] = [row[y], row[x]];
  }
}
function write(rows) {
  if (!output) return;
  const rounds = rows.map((row) => {
    const groups = Array.from({ length: q }, () => []);
    row.forEach((t, i) => groups[t].push(i + 1));
    return groups;
  });
  writeFileSync(
    output,
    JSON.stringify({
      players: n,
      tables: q,
      rounds,
      construction:
        "An itinerary exchange starting from a truncated resolvable design.",
    }) + "\n",
  );
}

function inspect(rows, stats, ceiling, seen) {
  const options = Array(ceiling + 1).fill(null),
    counts = new Uint32Array(ceiling + 1);
  const cost = new Int16Array(limit),
    delta = new Int32Array(limit);
  for (let x = 0; x < n; x++)
    for (let y = 0; y < x; y++) {
      const separate = full ^ stats.meets[x][y];
      // Switching on every differing round is just a global exchange of names.
      const enabled = separate & (separate - 1);
      if (!enabled) continue;
      cost.fill(0);
      let old = 0;
      for (let z = 0; z < n; z++) {
        if (z === x || z === y) continue;
        const a = stats.meets[x][z],
          b = stats.meets[y][z],
          mask = a | b;
        if (a & b || weight[mask] < 2) continue;
        // With at least two contacts, the only variable loss is whether z
        // saw just one of x and y. These are precisely two swap patterns.
        if (!a || !b) old++;
        const free = enabled & ~mask;
        for (const required of [a, b]) {
          if (required & ~enabled) continue;
          for (let rem = free; ; rem = (rem - 1) & free) {
            cost[required | rem]++;
            if (!rem) break;
          }
        }
      }
      const base = stats.total - old;
      if (base > ceiling) continue;
      for (let bits = enabled; bits; bits &= bits - 1) {
        const low = bits & -bits,
          k = index(low),
          a = rows[k][x],
          b = rows[k][y];
        delta[low] =
          salts[k][x][a] ^ salts[k][x][b] ^ salts[k][y][a] ^ salts[k][y][b];
      }
      for (let s = 0; ;) {
        s = (s - enabled) & enabled;
        if (!s) break;
        const low = s & -s;
        if (s !== low) delta[s] = delta[low] ^ delta[s ^ low];
        const next = base + cost[s],
          hash = stats.hash ^ delta[s];
        if (next > ceiling || seen.has(hash)) continue;
        if (random() * ++counts[next] < 1)
          options[next] = { x, y, swap: s, hash, next };
      }
    }
  return options;
}

const steps = Number(stepsArg ?? 1000),
  ceiling = Number(ceilingArg ?? 4);
let rows = clone(original),
  stats = describe(rows),
  best = stats.total;
if (ceiling < best)
  throw Error("Ceiling is below the starting number of repeated meetings.");
let bestRows = clone(rows);
const seen = new Set([stats.hash]);
let restarts = 0;
for (let step = 1; step <= steps && best > 0; step++) {
  const choices = inspect(rows, stats, ceiling, seen).filter(Boolean);
  if (!choices.length) {
    rows = clone(random() < 0.8 ? bestRows : original);
    stats = describe(rows);
    if (++restarts % 6 === 0) {
      seen.clear();
      seen.add(stats.hash);
    }
    continue;
  }
  let pick = choices[0];
  if (pick.next >= best && choices.length > 1 && random() < 0.18)
    pick = choices[1 + Math.floor(random() * (choices.length - 1))];
  move(rows, pick);
  stats = describe(rows);
  if (stats.total !== pick.next || stats.hash !== pick.hash)
    throw Error("Incremental and direct counts disagree.");
  seen.add(stats.hash);
  if (stats.total < best) {
    best = stats.total;
    bestRows = clone(rows);
    write(rows);
    console.log(JSON.stringify({ step, best }));
  }
}
console.log(JSON.stringify({ steps, best, restarts, states: seen.size }));
