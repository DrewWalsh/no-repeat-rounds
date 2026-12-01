// Exhaust minimum seat changes within the rounds damaged by removing people.
import {readFileSync, writeFileSync} from "node:fs";

const [file, id, nArg, output, limitArg] = process.argv.slice(2);
const n = Number(nArg), limit = Number(limitArg || 0);
if (![24,25,26].includes(n) || !output) throw Error("Use DATA R1|...|R7 24|25|26 OUTPUT [LIMIT].");
const book = JSON.parse(readFileSync(file,"utf8"));
const words = book.resolutions.find(d=>d.id===id).words.map(w=>[...w].map(Number));
const table = Array.from({length:9},()=>Array.from({length:7},()=>[]));
words.forEach((w,p)=>w.forEach((g,r)=>table[r][g].push(p)));
const key = (a,b) => a<b ? 28*a+b : 28*b+a;
const origin = new Int8Array(28*28).fill(-1);
for(let r=0;r<9;r++) for(const group of table[r]) for(const a of group) for(const b of group) {
  if (a<b) {
    if (origin[key(a,b)]!==-1) throw Error("Repeated pair in starting resolution.");
    origin[key(a,b)] = r;
  }
}
let examined=0, viable=0, nodes=0;
function trySet(removed) {
  examined++;
  const groups = table.map(rd=>rd.map(g=>g.filter(p=>!(removed & (1<<p)))));
  const deficits = groups.map(rd=>rd.flatMap((g,t)=>Array(Math.max(0,3-g.length)).fill(t)));
  const allMoves=[];
  function canRemove(a,b) {
    const r = origin[key(a,b)];
    return deficits[r].length>0 && groups[r][words[a][r]].length===4;
  }
  for(let r=0;r<9;r++) {
    if (!deficits[r].length) continue;
    const targets=deficits[r], moves=[], variants=[];
    function build(at,used) {
      if (at===targets.length) {
        const lost=new Set(), gained=new Set(), byRound=Array.from({length:9},()=>[]);
        for(let i=0;i<moves.length;i++) {
          const {p,from,to}=moves[i];
          for(const other of groups[r][from]) if(other!==p) lost.add(key(p,other));
          const newPartners = groups[r][to].concat(moves.slice(0,i).filter(m=>m.to===to).map(m=>m.p));
          for(const other of newPartners) {
            const pair=key(p,other);
            gained.add(pair);
            byRound[origin[pair]].push(pair);
          }
        }
        variants.push({r,moves:[...moves],lost,gained,byRound});
        return;
      }
      const to=targets[at];
      for(let from=0;from<7;from++) {
        if ((used & (1<<from)) || groups[r][from].length!==4) continue;
        for(const p of groups[r][from]) {
          if (at>0 && targets[at-1]===to && moves[at-1].p>=p) continue;
          if (!groups[r][to].every(other=>canRemove(p,other))) continue;
          if (moves.some(m=>m.to===to && !canRemove(p,m.p))) continue;
          moves.push({p,from,to});
          build(at+1,used | (1<<from));
          moves.pop();
        }
      }
    }
    build(0,0);
    if (!variants.length) return false;
    allMoves.push(variants);
  }
  viable++;
  function compatible(a,b) {
    return a.byRound[b.r].every(pair=>b.lost.has(pair)) &&
      b.byRound[a.r].every(pair=>a.lost.has(pair)) &&
      [...a.gained].every(pair=>!b.gained.has(pair));
  }
  function visit(rest,chosen) {
    if (!rest.length) return chosen;
    nodes++;
    rest.sort((a,b)=>a.length-b.length);
    for(const option of rest[0]) {
      const tail=rest.slice(1).map(variants=>variants.filter(other=>compatible(option,other)));
      if (tail.some(v=>!v.length)) continue;
      const match=visit(tail,[...chosen,option]);
      if (match) return match;
    }
    return null;
  }
  const win=visit(allMoves,[]);
  if (!win) return false;
  const names=new Map();
  for(let p=0;p<28;p++) if(!(removed & (1<<p))) names.set(p,names.size+1);
  for(const {r,moves} of win) for(const {p,from,to} of moves) {
    groups[r][from]=groups[r][from].filter(x=>x!==p);
    groups[r][to].push(p);
  }
  const rounds=groups.map(rd=>rd.map(g=>g.map(p=>names.get(p))));
  const item={players:n,tables:7,rounds,source:book.doi,
    construction:`Rebalanced the damaged rounds of resolution ${id} on 28 points after removing ${28-n} people.`};
  writeFileSync(output,JSON.stringify(item)+"\n");
  console.log("SOLUTION",id,n,"removed",Array.from({length:28},(_,p)=>p).filter(p=>removed&(1<<p)),win.map(x=>[x.r,x.moves]));
  return true;
}
function enumerate(start,left,mask) {
  if (limit && examined>=limit) return false;
  if (!left) return trySet(mask);
  for(let p=start;p<=28-left;p++) if(enumerate(p+1,left-1,mask | (1<<p))) return true;
  return false;
}
const solved=enumerate(0,28-n,0);
console.log(JSON.stringify({id,n,examined,viable,nodes,solved}));
