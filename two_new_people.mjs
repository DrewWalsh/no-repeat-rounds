// Keep the meetings of a fixed subset of a 28-person unital. In each round,
// seat two new people wherever both table sizes and their past meetings allow.
import { readFileSync, writeFileSync } from "node:fs";

const [dataFile, targetArg, designId, samplesArg, output, seedArg] = process.argv.slice(2);
const target = Number(targetArg), samples = Number(samplesArg);
if (![24,25,26].includes(target) || !output || !dataFile) {
  throw Error("Use: node two_new_people.mjs DATA 24|25|26 R1|...|R7 TRIALS OUTPUT [SEED]. Use 0 trials for all subsets.");
}
const input = JSON.parse(readFileSync(dataFile, "utf8"));
const table = Array.from({length:9}, () => new Uint32Array(7));
let roster;
if (Array.isArray(input.rounds)) {
  roster = input.players;
  if (roster>30 || input.tables!==7 || input.rounds.length!==9) throw Error("Expected a seven-table nine-round input with at most 30 people.");
  input.rounds.forEach((groups,r)=>groups.forEach((people,t)=>{
    for(const p of people) table[r][t] |= 1 << (p-1);
  }));
} else {
  const design = input.resolutions.find(d => d.id === designId);
  if (!design) throw Error("Unknown resolution");
  roster = design.words.length;
  for (const [p,word] of design.words.entries()) {
    for (let r=0; r<9; r++) table[r][Number(word[r])] |= 1 << p;
  }
}
const popByte = new Uint8Array(256);
for (let i=1;i<256;i++) popByte[i] = 1 + popByte[i & (i-1)];
function count(value) {
  return popByte[value & 255] + popByte[(value>>>8) & 255] +
    popByte[(value>>>16) & 255] + popByte[(value>>>24) & 255];
}
let seed = Number(seedArg ?? 391) >>> 0;
function randomIndex(n) {
  seed = (Math.imul(seed,1664525) + 1013904223) >>> 0;
  return Math.floor((seed/4294967296)*n);
}

const removedCount = roster+2-target;
const selected = new Array(9);
let attempted=0, eligible=0, nodes=0;
function attempt(removed) {
  attempted++;
  const choices=[];
  for (let r=0;r<9;r++) {
    const sizes = Array.from(table[r], block => 4-count(block & ~removed));
    let need = 0;
    for(const vacancies of sizes) need += Math.max(0,vacancies-1);
    if (need > 2) return false;
    const moves=[];
    for(let a=0;a<7;a++) for(let b=0;b<7;b++) {
      if (!sizes[a] || !sizes[b] || (a===b && sizes[a]<2)) continue;
      const first = sizes[a]>=2 ? 1 : 0;
      const second = sizes[b]-(a===b ? 1 : 0)>=2 ? 1 : 0;
      if (first+second !== need) continue;
      moves.push({a,b,first:table[r][a] & ~removed,second:table[r][b] & ~removed});
    }
    if (!moves.length) return false;
    choices.push({r,moves});
  }
  eligible++;
  choices.sort((a,b)=>a.moves.length-b.moves.length);
  function place(j,seenA,seenB,met,different) {
    if (j===9) return true;
    nodes++;
    const {r,moves}=choices[j];
    for(const move of moves) {
      if ((!different && move.a>move.b) || (met && move.a===move.b)) continue;
      if ((seenA & move.first) || (seenB & move.second)) continue;
      selected[r]=move;
      if (place(j+1,seenA|move.first,seenB|move.second,
                met || move.a===move.b,different || move.a!==move.b)) return true;
    }
    return false;
  }
  if (!place(0,0,0,false,false)) return false;
  const people = Array.from({length:roster},(_,i)=>i).filter(i=>!(removed & (1<<i)));
  const rounds = table.map((groups,r)=>Array.from(groups,(block,t)=>{
    const seated = [];
    people.forEach((p,i)=>{ if (block & (1<<p)) seated.push(i+1); });
    if (selected[r].a===t) seated.push(target-1);
    if (selected[r].b===t) seated.push(target);
    return seated;
  }));
  const result = {players:target,tables:7,source:input.doi ?? input.source,
    construction:`Replaced ${removedCount} people of the ${roster}-person schedule ${designId} by two new itineraries.`,rounds};
  writeFileSync(output,JSON.stringify(result)+"\n");
  console.log("SOLUTION",designId,target,"removed",Array.from({length:roster},(_,i)=>i).filter(i=>removed&(1<<i)),"tracks",selected.map(s=>s.a).join(""),selected.map(s=>s.b).join(""));
  return true;
}
function all(start,left,mask) {
  if (!left) return attempt(mask);
  for(let p=start;p<=roster-left;p++) if(all(p+1,left-1,mask | (1<<p))) return true;
  return false;
}
let solved=false;
if (!samples) solved=all(0,removedCount,0);
else for(let i=0;i<samples && !solved;i++) {
  let mask=0;
  while(count(mask)<removedCount) mask |= 1 << randomIndex(roster);
  solved=attempt(mask);
}
console.log(JSON.stringify({design:designId,target,attempted,eligible,nodes,solved}));
