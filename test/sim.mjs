// Headless economy check: bots of three skill levels play whole runs with the real rules. Field results are drawn from odds.
import * as S from '../src/sim.js';
const SK={good:{win:.94,ev:1,min:2.3},okay:{win:.80,ev:.6,min:3.0},poor:{win:.60,ev:.3,min:3.6}};
function run(seed,k){const s=S.newRun(seed),q=SK[k];let min=1,steps=0,stuck=0;const rr=()=>S.R(s);
 while(s.stage==='play'&&steps++<200){S.miles(s);
  for(const j of [...s.jobs])if(j.to===s.at){min+=q.min*(j.type==='parcel'?.35:j.type==='bounty'?1:.8);if(rr()<q.win-(j.tier-1)*.05){if(j.dax&&rr()>q.win){S.drop(s,j,false)}else S.pay(s,j)}else{S.drop(s,j);s.cr=Math.max(0,s.cr-25)}}
  for(const [w] of S.LOGS)if(w===s.at&&!s.logs.includes(w)&&rr()<q.ev){s.logs.push(w);min+=.8}if(s.logs.length===3&&s.at==='halcyon'&&!s.lit){S.light(s,rr()<.5?'on':'off');min+=.5}
  for(const m in S.MATES)if(S.MATES[m].at===s.at&&!s.mates.includes(m)&&s.mates.length<3&&s.cr>S.MATES[m].c+60){s.cr-=S.MATES[m].c;s.mates.push(m)}
  if(s.hull<50&&s.cr>S.repairCost(s)+30){s.cr-=S.repairCost(s);s.hull=100}
  if(rr()<q.ev+.2)for(const u of S.WORLDS[s.at].sell.concat(Object.keys(S.UP)))if(S.price(s,u)&&s.cr>S.price(s,u)+70){S.buy(s,u);min+=.2;break}
  S.miles(s);if(s.stage!=='play')break;
  for(const j of [...s.board[s.at]].sort((a,b)=>b.tier-a.tier))if(s.jobs.length<S.jobSlots(s)&&!(k==='good'?0:j.tier===3&&s.up.coat+s.up.caster<1))S.take(s,j);
  const opts=Object.keys(S.WORLDS).filter(w=>w!==s.at&&S.fare(s,w)<=s.cr);if(!opts.length){stuck++;s.cr+=30;s.day++;S.rival(s,1);continue}
  if(s.jobs.some(j=>j.to===s.at))continue;
  const val=w=>s.jobs.filter(j=>j.to===w).length*3+(s.seen[w]?0:.5)+(S.LOGS.some(l=>l[0]===w&&!s.logs.includes(w))?q.ev:0)+(s.logs.length===3&&!s.lit&&w==='halcyon'?3:0)-S.dist(s.at,w)/40+rr()*.3;const to=opts.sort((a,b)=>val(b)-val(a))[0];const t=S.travel(s,to);min+=.5;
  if(t.ev){min+=.35;const o=t.ev.o.filter(o=>!o.cost||s.cr>=o.cost).sort((a,b)=>S.odds(s,b)-S.odds(s,a));S.choose(s,rr()<.5?o[0]:o[rr()*o.length|0])}}
 return{min,day:s.day,tales:s.tales.length,dax:s.dax.p,stage:s.stage,stuck,done:s.done,cr:s.cr,up:Object.values(s.up).reduce((a,b)=>a+b),bad:Number.isNaN(s.cr)||s.cr<0||s.hull<=0,steps}}
const med=a=>a.sort((x,y)=>x-y)[a.length>>1];let fail=0;for(const k in SK){const r=[];for(let i=0;i<400;i++)r.push(run(1000+i*77,k));const m=f=>med(r.map(f)).toFixed(1);console.log(k.padEnd(5),'minutes',m(x=>x.min),'days',m(x=>x.day),'jobs',m(x=>x.done),'upgrades',m(x=>x.up),'Dax at end',m(x=>x.dax),'you first',(r.filter(x=>x.stage==='duel').length/4).toFixed(0)+'%','stuck',r.filter(x=>x.stuck).length,'broken',r.filter(x=>x.bad).length,'unfinished',r.filter(x=>x.stage==='play').length);if(r.some(x=>x.bad||x.stage==='play'))fail=1}
process.exit(fail);
