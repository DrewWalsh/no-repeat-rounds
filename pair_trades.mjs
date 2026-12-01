// Exchange two people's table assignments in any subset of the rounds.
import {readFileSync,writeFileSync} from "node:fs";
import {pathToFileURL} from "node:url";

function expand(item){
  if(Array.isArray(item.rounds))return item.rounds;
  const forward=[0];
  for(const size of item.cycles){
    const start=forward.length;
    for(let i=0;i<size;i++)forward.push(start+(i+1)%size);
  }
  const rounds=[...(item.fixedRounds??[])];
  for(let seated of item.starters??[item.starter]){
    for(let i=0;i<(item.period??item.rounds);i++){
      rounds.push(seated);seated=seated.map(g=>g.map(p=>forward[p]));
    }
  }
  return rounds;
}

export function improve(item,{steps=50000,seed=1,sample=12,onRecord=()=>{}}={}){
  const rounds=expand(item),R=rounds.length,n=item.players,q=item.tables;
  if(R<2||R>16||!Number.isSafeInteger(n)||n<2||q<2)throw Error("Use 2 to 16 rounds and a numbered roster.");
  const sizes=[...rounds[0]].map(g=>g.length).sort((a,b)=>a-b);
  const position=new Int16Array(n*R);
  for(const [r,groups] of rounds.entries()){
    const roster=groups.flat().sort((a,b)=>a-b);
    if(groups.length!==q||groups.map(g=>g.length).sort((a,b)=>a-b).some((k,i)=>k!==sizes[i])||
       roster.length!==n||roster.some((p,i)=>p!==i+1))throw Error("Invalid seating.");
    groups.forEach((g,t)=>g.forEach(p=>{position[(p-1)*R+r]=t;}));
  }
  let state=seed>>>0||1;
  const random=k=>{state^=state<<13;state^=state>>>17;state^=state<<5;return Math.floor((state>>>0)*k/4294967296);};
  const cells=new Int16Array(R*R*q*q);
  const conflicts=new Set();
  const pairID=(r,s)=>(r*R+s)*q*q;
  function increment(i,d){
    cells[i]+=d;
    if(cells[i]===2&&d===1)conflicts.add(i);
    if(cells[i]===1&&d===-1)conflicts.delete(i);
  }
  function rebuild(layout){
    position.set(layout);cells.fill(0);conflicts.clear();let energy=0;
    for(let p=0;p<n;p++)for(let r=0;r<R;r++)for(let s=r+1;s<R;s++){
      const i=pairID(r,s)+position[p*R+r]*q+position[p*R+s];
      energy+=cells[i];increment(i,1);
    }
    return energy;
  }
  function output(){
    const result=Array.from({length:R},()=>Array.from({length:q},()=>[]));
    for(let p=0;p<n;p++)for(let r=0;r<R;r++)result[r][position[p*R+r]].push(p+1);
    return {players:n,tables:q,rounds:result,...(item.tableSizes?{tableSizes:item.tableSizes}:{}),
      construction:"Two-person itinerary exchanges, with all subsets of the affected rounds considered."};
  }
  const cut=new Int16Array(1<<(R-1)),weights=new Int16Array(R*R),totals=new Int16Array(R),
    sub=new Int16Array(1<<(R-1)),active=new Int16Array(R),index=new Int16Array(R);
  function trade(x,y,r1,r2){
    let d=0;totals.fill(0);index.fill(-1);
    for(let r=0;r<R;r++)if(position[x*R+r]!==position[y*R+r]){index[r]=d;active[d++]=r;}
    if(d<2||index[r1]<0||index[r2]<0)return null;
    for(let i=0;i<d;i++)for(let j=0;j<i;j++){
      const r=active[j],s=active[i],base=pairID(r,s),a=position[x*R+r]*q,b=position[y*R+r]*q,
        c=position[x*R+s],e=position[y*R+s];
      const w=2+cells[base+a+e]+cells[base+b+c]-cells[base+a+c]-cells[base+b+e];
      weights[i*R+j]=w;totals[i]+=w;totals[j]+=w;
    }
    // The cut and its complement differ only by the two participants' names.
    // Fix the final active coordinate to zero, and enumerate every other cut.
    cut[0]=0;
    let best=Infinity,mask=0,equal=0,tests=0;
    const gate1=1<<index[r1],gate2=1<<index[r2];
    for(let i=0;i<d-1;i++){
      const front=1<<i,base=i*R;sub[0]=0;
      for(let m=0;m<front;m++){
        if(m){const bit=m&-m;sub[m]=sub[m^bit]+weights[base+31-Math.clz32(bit)];}
        const candidate=m|front,score=cut[m]+totals[i]-2*sub[m];cut[candidate]=score;
        if(Boolean(candidate&gate1)===Boolean(candidate&gate2))continue;
        tests++;
        if(score<best){best=score;mask=candidate;equal=1;}
        else if(score===best && random(++equal)===0)mask=candidate;
      }
    }
    if(!tests)return null;
    let flip=0;
    for(let i=0;i<d;i++)if(mask&(1<<i))flip|=1<<active[i];
    return {x,y,flip,score:best};
  }
  function apply(x,y,mask){
    let change=0;
    for(let r=0;r<R;r++)for(let s=r+1;s<R;s++){
      if(!(((mask>>r)^(mask>>s))&1))continue;
      const a=position[x*R+r]*q,b=position[y*R+r]*q,c=position[x*R+s],d=position[y*R+s],base=pairID(r,s);
      if(a===b||c===d)continue;
      change+=2+cells[base+a+d]+cells[base+b+c]-cells[base+a+c]-cells[base+b+d];
      increment(base+a+c,-1);increment(base+b+d,-1);increment(base+a+d,1);increment(base+b+c,1);
    }
    for(let r=0;r<R;r++)if(mask&(1<<r)){
      const a=x*R+r,b=y*R+r,t=position[a];position[a]=position[b];position[b]=t;
    }
    return change;
  }
  const cooling=new Int32Array(n*n);
  let energy=rebuild(position),best=energy,top=position.slice(),stale=0,step=0;
  onRecord(output(),best,0);
  for(step=1;step<=steps && best;step++){
    if(stale>=450 || energy>best+8){
      energy=rebuild(top);cooling.fill(0);stale=0;
      for(let k=0,limit=1+random(5);k<limit;k++){
        const x=random(n),y=(x+1+random(n-1))%n;
        energy+=apply(x,y,1+random((1<<R)-2));
      }
    }
    if(!energy){best=0;top=position.slice();onRecord(output(),0,step);break;}
    const collision=[...conflicts][random(conflicts.size)],rs=Math.floor(collision/(q*q)),r=Math.floor(rs/R),s=rs%R,
      a=Math.floor(collision/(q))%q,b=collision%q;
    const group=[];
    for(let x=0;x<n;x++)if(position[x*R+r]===a&&position[x*R+s]===b)group.push(x);
    const x=group[random(group.length)];
    let choice=null,ties=0;
    const others=Array.from({length:n},(_,i)=>i);
    for(let k=0;k<n;k++){
      const h=k+random(n-k);[others[k],others[h]]=[others[h],others[k]];
      const y=others[k];
      if(position[y*R+r]===a||position[y*R+s]===b)continue;
      const offer=trade(x,y,r,s);
      if(!offer)continue;
      if(cooling[x*n+y]>step&&energy+offer.score>=best)continue;
      if(!choice||offer.score<choice.score){choice=offer;ties=1;}
      else if(offer.score===choice.score&&random(++ties)===0)choice=offer;
      if(k>=sample&&choice.score<=0)break;
    }
    if(!choice){stale+=20;continue;}
    const actual=apply(choice.x,choice.y,choice.flip);
    if(actual!==choice.score)throw Error("The cut and direct table intersections disagree.");
    energy+=actual;cooling[choice.x*n+choice.y]=cooling[choice.y*n+choice.x]=step+5+random(9);
    stale++;
    if(energy<best){
      if(energy!==rebuild(position))throw Error("Inconsistent pair count.");
      best=energy;top=position.slice();stale=0;onRecord(output(),best,step);
    }
  }
  if(best!==rebuild(top))throw Error("The best seating has an inconsistent pair count.");
  return {seating:output(),energy:best,steps:step-1};
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  const [input,output,steps="50000",seed="1",sample="12"]=process.argv.slice(2);
  const item=JSON.parse(readFileSync(input,"utf8"));
  const result=improve(item,{steps:Number(steps),seed:Number(seed),sample:Number(sample),
    onRecord:(seating,energy,step)=>{
      console.log(JSON.stringify({energy,step}));
      if(output)writeFileSync(output,JSON.stringify({...seating,remainingConflicts:energy})+"\n");
    }});
  console.log(JSON.stringify({final:result.energy,steps:result.steps}));
}
