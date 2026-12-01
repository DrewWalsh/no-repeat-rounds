// Search for one seating whose images under a permutation give every round.
// Usage: node orbit-search.mjs tables rounds cycles seed steps [output.json]
import { readFileSync, writeFileSync } from "node:fs";

const [tableArg, roundArg, cycleArg, seedArg, stepsArg, output, nearOutput, symmetryFile] = process.argv.slice(2);
const tables = Number(tableArg), rounds = Number(roundArg);
const cycles = (cycleArg ?? "").split(",").map(Number);
const players = cycles.reduce((a, b) => a+b, 0);
const seed = Number(seedArg ?? 1), steps = Number(stepsArg ?? 1000000);
// A smaller period permits several independent starter rounds and fixed rounds.
const symmetry = symmetryFile ? JSON.parse(readFileSync(symmetryFile,"utf8")) : {};
const period = symmetry.period ?? rounds;
const fixed = symmetry.fixedRounds ?? [];
const starterCount = (rounds-fixed.length)/period;
if (![tables, rounds, seed, steps, ...cycles].every(Number.isSafeInteger) ||
    tables < 2 || rounds < 2 || !Number.isSafeInteger(period) || period<1 ||
    !Number.isSafeInteger(starterCount) || starterCount<1 ||
    steps < 1 || cycles.some(c => c < 1 || period % c) ||
    players < tables*2 || players > tables*tables || seed < 1 || seed > 0xffffffff) {
  throw Error("Supply table count, round count, comma-separated cycle lengths dividing the round count, a positive 32-bit seed, and a move budget.");
}

let state = seed;
function random() {
  state ^= state << 13;
  state ^= state >>> 17;
  state ^= state << 5;
  return (state >>> 0) / 4294967296;
}
const integer = n => Math.floor(random()*n);
const image = [];
for (const length of cycles) {
  const start = image.length;
  for (let i=0; i<length; i++) image.push(start+(i+1)%length);
}
const orbit = new Int32Array(players*players).fill(-1);
const lengths = [];
for (let a=0; a<players; a++) {
  for (let b=a+1; b<players; b++) {
    if (orbit[a*players+b] >= 0) continue;
    let x=a, y=b, count=0;
    while (orbit[x*players+y] < 0) {
      orbit[x*players+y] = orbit[y*players+x] = lengths.length;
      x=image[x]; y=image[y]; count++;
    }
    lengths.push(count);
  }
}
const groups = [], tableOf = [], partners = [];
for (let g=0; g<tables*starterCount; g++) {
  const size = Math.floor(players/tables) + Number(g%tables < players%tables);
  const group = Array.from({length:size}, (_,i) => tableOf.length+i);
  groups.push(group);
  for (const slot of group) {
    tableOf[slot]=g;
    partners[slot] = group.filter(i => i !== slot);
  }
}
const occupied=new Set();
const fixedPairs=new Set();
const expectedSizes=groups.slice(0,tables).map(g=>g.length).sort((a,b)=>a-b).join(",");
for (const round of fixed) {
  if (round.map(g=>g.length).sort((a,b)=>a-b).join(",") !== expectedSizes ||
      [...round.flat()].sort((a,b)=>a-b).some((v,i)=>v !== i+1)) throw Error("Invalid fixed round");
  const set=new Set(round.map(g=>[...g].sort((a,b)=>a-b).join(",")));
  for (const group of round) {
    if (!set.has(group.map(p=>image[p-1]+1).sort((a,b)=>a-b).join(","))) throw Error("Fixed round is not invariant");
    for (let i=0;i<group.length;i++) for(let j=0;j<i;j++){
      const a=group[i]-1,b=group[j]-1,key=Math.min(a,b)*players+Math.max(a,b);
      if(fixedPairs.has(key)) throw Error("Fixed rounds repeat a pair");
      fixedPairs.add(key); occupied.add(orbit[a*players+b]);
    }
  }
}
const required = groups.reduce((sum,g) => sum+g.length*(g.length-1)/2, 0);
const usable = lengths.filter((x,i) => x === period && !occupied.has(i)).length;
if (usable < required) {
  console.log(JSON.stringify({cycles, required, usable, reason:"too few full-length pair orbits"}));
  process.exit(0);
}

const counts = new Int16Array(lengths.length);
const short = Uint8Array.from(lengths, (x,i) => Number(x !== period || occupied.has(i)));
let seats = [], energy = 0, best = Infinity, bestSeats;
function adjust(a, b, delta) {
  const id=orbit[a*players+b];
  if (delta > 0) energy += counts[id]+short[id];
  counts[id] += delta;
  if (delta < 0) energy -= counts[id]+short[id];
}
function rebuild(arrangement) {
  seats = [...arrangement]; counts.fill(0); energy=0;
  for (const group of groups) for (let i=0; i<group.length; i++) {
    for (let j=0; j<i; j++) adjust(seats[group[i]], seats[group[j]], 1);
  }
}
function swap(a, b) {
  const p=seats[a], q=seats[b];
  for (const j of partners[a]) adjust(p,seats[j],-1);
  for (const j of partners[b]) adjust(q,seats[j],-1);
  for (const j of partners[a]) adjust(q,seats[j],1);
  for (const j of partners[b]) adjust(p,seats[j],1);
  seats[a]=q; seats[b]=p;
}
function move() {
  const offset=starterCount === 1 ? 0 : players*integer(starterCount);
  let a=offset+integer(players), b=offset+integer(players);
  while (tableOf[a] === tableOf[b]) b=offset+integer(players);
  return [a,b];
}
function shuffle() {
  const values=Array.from({length:players},(_,i)=>i);
  for (let i=players-1; i>0; i--) {
    const j=integer(i+1), v=values[i]; values[i]=values[j]; values[j]=v;
  }
  return values;
}

const epoch=32000;
const temperatures = Array.from({length:256},(_,i)=>1.35*Math.pow(0.045/1.35,i/255));
let used=0;
while (used < steps && best > 0) {
  const restart=Math.floor(used/epoch);
  if (!bestSeats || restart%4 === 0) rebuild(Array.from({length:starterCount},shuffle).flat());
  else {
    rebuild(bestSeats);
    for (let i=0; i<2+restart%6; i++) swap(...move());
  }
  for (let k=0; k<epoch && used<steps; k++) {
    const [a,b]=move(), old=energy;
    swap(a,b);
    const diff=energy-old, temp=temperatures[Math.floor(k*256/epoch)];
    if (diff > 0 && random() >= Math.exp(-diff/temp)) swap(a,b);
    used++;
    if (energy < best) { best=energy; bestSeats=[...seats]; }
    if (best === 0) break;
  }
}
const result={players,tables,rounds,cycles,seed,moves:used,remainingConflicts:best};
const flatGroups=groups.map(g=>g.map(i=>bestSeats[i]+1).sort((a,b)=>a-b));
const starterData = starterCount===1 && fixed.length===0
  ? {starter:flatGroups}
  : {period,fixedRounds:fixed,starters:Array.from({length:starterCount},(_,i)=>flatGroups.slice(i*tables,(i+1)*tables))};
if (nearOutput && nearOutput !== "-") writeFileSync(nearOutput,JSON.stringify({...result,...starterData},null,2)+"\n");
if (best === 0) {
  Object.assign(result,starterData);
  if (output && output !== "-") writeFileSync(output,JSON.stringify(result,null,2)+"\n");
}
console.log(JSON.stringify(result));
