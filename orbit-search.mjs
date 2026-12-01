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
const sizes = symmetry.tableSizes ?? Array.from({length:tables},(_,i)=>
  Math.floor(players/tables) + Number(i < players%tables));
if (!Array.isArray(sizes) || sizes.length !== tables ||
    sizes.some(n=>!Number.isSafeInteger(n) || n<1) ||
    sizes.reduce((total,n)=>total+n,0)!==players) throw Error("Table sizes must partition the roster.");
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
  const size = sizes[g%tables];
  const group = Array.from({length:size}, (_,i) => tableOf.length+i);
  groups.push(group);
  for (const slot of group) {
    tableOf[slot]=g;
    partners[slot] = group.filter(i => i !== slot);
  }
}
const anchors = symmetry.anchors ?? sizes.map(() => []);
if (!Array.isArray(anchors) || anchors.length !== tables ||
    anchors.some((group,i) => !Array.isArray(group) || group.length>sizes[i]) ||
    anchors.flat().some(v=>!Number.isSafeInteger(v)||v<1||v>players) ||
    new Set(anchors.flat()).size!==anchors.flat().length)
  throw Error("Anchors must be distinct people assigned to valid table seats in each starter.");
const anchored = new Set(anchors.flat().map(v=>v-1));
const template = new Int32Array(players).fill(-1);
for (let i=0;i<tables;i++)
  anchors[i].forEach((v,j)=>{template[groups[i][j]]=v-1;});
const movable = Array.from({length:players},(_,i)=>i).filter(i=>template[i]<0);
const spare = Array.from({length:players},(_,i)=>i).filter(i=>!anchored.has(i));
if (new Set(movable.map(i=>tableOf[i])).size<2)
  throw Error("At least two tables must have movable seats.");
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
  let a=offset+movable[integer(movable.length)], b=offset+movable[integer(movable.length)];
  while (tableOf[a] === tableOf[b]) b=offset+movable[integer(movable.length)];
  return [a,b];
}
function shuffle() {
  const values=[...spare];
  for (let i=values.length-1; i>0; i--) {
    const j=integer(i+1), v=values[i]; values[i]=values[j]; values[j]=v;
  }
  const arrangement=Array.from(template);
  movable.forEach((s,i)=>{arrangement[s]=values[i];});
  return arrangement;
}

const epoch=32000;
const temperatures = Array.from({length:256},(_,i)=>1.35*Math.pow(0.045/1.35,i/255));
let used=0;
if (symmetry.initial) {
  if (symmetry.initial.length !== starterCount) throw Error("Incorrect initial starter count");
  const layout=[];
  for (const round of symmetry.initial) {
    const remaining=[...round];
    const ordered=sizes.map((size,t)=>{
      const index=remaining.findIndex(g=>g.length===size && anchors[t].every(v=>g.includes(v)) &&
        g.every(v=>!anchored.has(v-1) || anchors[t].includes(v)));
      if(index<0) throw Error("The starting partition must respect table sizes and anchors.");
      const [group]=remaining.splice(index,1);
      return [...anchors[t], ...group.filter(v=>!anchored.has(v-1))];
    });
    if (ordered.map(g=>g.length).sort((a,b)=>a-b).join(",")!==expectedSizes ||
        ordered.flat().sort((a,b)=>a-b).some((v,i)=>v!==i+1)) throw Error("Invalid starting partition");
    layout.push(...ordered.flat().map(p=>p-1));
  }
  rebuild(layout); best=energy; bestSeats=[...seats];
}
function tabuSearch() {
  const tabu=new Int32Array(starterCount*players*tables);
  let sinceBest=0;
  if (!bestSeats) {
    rebuild(Array.from({length:starterCount},shuffle).flat());
    best=energy; bestSeats=[...seats];
  }
  while (used<steps && best>0) {
    if (sinceBest>=1800) {
      rebuild(bestSeats);
      for(let k=0, count=3+integer(9); k<count; k++) swap(...move());
      tabu.fill(0);
      sinceBest=0;
    }
    let conflicts=0, first=-1, second=-1;
    for (const group of groups) for (let i=1;i<group.length;i++) for(let j=0;j<i;j++) {
      const a=group[i],b=group[j],key=orbit[seats[a]*players+seats[b]];
      if ((counts[key]>1 || short[key]) && integer(++conflicts)===0) { first=a;second=b; }
    }
    if (!conflicts) {
      best=energy; bestSeats=[...seats]; break;
    }
    const offset=Math.floor(first/players)*players;
    let bestMove=Infinity, ties=0, selectedA=-1, selectedB=-1;
    for (const a of [first,second]) for (const relative of movable) {
      const b=offset+relative;
      if(template[a-offset]>=0 || tableOf[a]===tableOf[b]) continue;
      const p=seats[a],q=seats[b];
      const barred=tabu[(offset+p)*tables+tableOf[b]%tables]>used || tabu[(offset+q)*tables+tableOf[a]%tables]>used;
      swap(a,b);
      const score=energy;
      swap(a,b);
      if (barred && score>=best) continue;
      if (score<bestMove || (score===bestMove && integer(++ties)===0)) {
        if(score<bestMove) ties=1;
        bestMove=score;selectedA=a;selectedB=b;
      }
    }
    if (selectedA<0) [selectedA,selectedB]=move();
    const roundOffset=Math.floor(selectedA/players)*players;
    tabu[(roundOffset+seats[selectedA])*tables+tableOf[selectedA]%tables]=used+4+integer(8);
    tabu[(roundOffset+seats[selectedB])*tables+tableOf[selectedB]%tables]=used+4+integer(8);
    swap(selectedA,selectedB);
    used++; sinceBest++;
    if(energy<best) { best=energy;bestSeats=[...seats];sinceBest=0; }
  }
}
if (symmetry.mode==="tabu") tabuSearch();
while (used < steps && best > 0) {
  const restart=Math.floor(used/epoch);
  if (restart===0 && symmetry.initial) rebuild(bestSeats);
  else if (!bestSeats || restart%4 === 0) rebuild(Array.from({length:starterCount},shuffle).flat());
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
if (symmetry.tableSizes) result.tableSizes=sizes;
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
