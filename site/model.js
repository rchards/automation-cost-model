// Task-based model of a job. Every cost is relative to today's cost of the same work.
const DEFAULTS={robots:false,years:0,drop:.03,learn:.02,review:.27,strict:2.1,gather:.19,brief:15,size:1,loss:0,compute:7.5,load:1.3,sigma:.5,eta:1,take:1,partial:false,hard:false,freq:false};
// One tested task: human time (tau) and full cost (c) with AI, as shares of doing it by hand.
function taskCost(t,wage,p){
  let k=p.hard?6:3; if(t[k]==null)k=p.hard?3:6; if(t[k]==null)return null;
  const h=t[k]*p.size, left=t[k+1]/60*p.strict*p.size, n=t[k+2]*p.size;
  const files=h*p.gather, all=h+files, W=wage*p.load;
  const person=files+p.brief/60+p.review*h+left;
  const ai=(p.compute+n*p.loss)/(all*W);
  return {all,tau:person/all,c:Math.max(person/all+ai,.001),n,W,parts:[files/all,p.brief/60/all,p.review*h/all,left/all,ai]};
}
function cdf(x){const t=1/(1+.2316419*Math.abs(x)),d=.3989422804*Math.exp(-x*x/2)*t*(.31938153+t*(-.356563782+t*(1.781477937+t*(-1.821255978+t*1.330274429))));return x>0?1-d:d}
function run(D,p){
  const sg=Math.abs(p.sigma-1)<1e-4?1.0001:p.sigma, wi=p.freq?2:1;
  const J=D.jobs.map((j,i)=>({i,code:j[0],name:j[1],family:j[2],wage:j[3],emp:j[4],part:j[4+wi],can:j[6+wi],cannot:j[8+wi],bot:0,comp:0,used:0,saveT:0,S:0,C:0,ca:0,ta:0,wt:0,tasks:[]}));
  const F={};
  for(const t of D.tasks){
    const j=J[t[0]],w=t[wi]; j.comp+=w;
    const r=taskCost(t,j.wage,p); if(!r){continue}
    const use=r.c<1; j.tasks.push({name:t[9],w,use,...r});
    const f=F[j.family]??={w:0,c:0,t:0}; const c=use?r.c:1,ta=use?r.tau:1;
    f.w+=w;f.c+=w*c;f.t+=w*ta; j.wt+=w;j.ca+=w*c;j.ta+=w*ta;
    if(use){j.used+=w*p.take;j.saveT+=w*p.take*(1-r.tau);j.S+=w*p.take*r.tau*r.c**-sg;j.C+=w*p.take*r.c**(1-sg)}
  }
  let allF={w:0,c:0,t:0}; for(const f of Object.values(F)){allF.w+=f.w;allF.c+=f.c;allF.t+=f.t}
  for(const j of J){
    // computer part of mixed tasks was never tested: assume it goes like the job's tested tasks (or its family's)
    if(p.partial&&j.part>0){const f=j.wt?{w:j.wt,c:j.ca,t:j.ta}:(F[j.family]||allF),c=f.c/f.w,ta=f.t/f.w,w=j.part*p.take;
      if(c<1){j.used+=w;j.saveT+=w*(1-ta);j.S+=w*ta*c**-sg;j.C+=w*c**(1-sg)}}
    // robots: spread of robot-to-person cost over physical work, lower where pay is higher, falling each year
    if(p.robots){const R=D.robot,g=R.mu-Math.log(j.wage/R.wage)+p.years*Math.log(1-p.drop),can=j.can+j.cannot*(1-(1-p.learn)**p.years),q=cdf(-g/R.s);
      if(q>1e-9){const w=can*q*p.take,c=Math.max(Math.exp(g+R.s*R.s/2)*cdf(-(g+R.s*R.s)/R.s)/q,.02);j.bot=w;j.used+=w;j.C+=w*c**(1-sg)}}
    const rest=1-j.used; j.S+=rest;j.C+=rest;
    j.P=j.C**(1/(1-sg));                       // unit cost of the job's output
    j.hoursUnit=j.S*j.P**sg;                   // hours for the same output
    j.hours=j.S*j.P**(sg-p.eta);               // hours after demand responds
    j.even=j.P<1-1e-9?sg+Math.log(j.S)/Math.log(j.P):null; // demand elasticity that keeps hours level
  }
  let B=0,E=0,s={comp:0,used:0,saveT:0,cost:0,hoursUnit:0,hours:0,grow:0};
  for(const j of J){const b=j.emp*j.wage;B+=b;E+=j.emp;
    s.comp+=b*j.comp;s.used+=b*j.used;s.saveT+=b*j.saveT;s.cost+=b*(1-j.P);s.hoursUnit+=j.emp*j.hoursUnit;s.hours+=j.emp*j.hours;if(j.hours>=1&&j.used>0)s.grow+=j.emp}
  for(const k of['comp','used','saveT','cost'])s[k]/=B; for(const k of['hoursUnit','hours','grow'])s[k]/=E;
  // work-weighted saving inside tested tasks, and the mistake cost that wipes it out
  let a=0,b=0,g=0,n=0; s.parts=[0,0,0,0,0]; for(const j of J)for(const t of j.tasks){const m=j.emp*j.wage*t.w; a+=m*(1-t.tau);b+=m; t.parts.forEach((v,i)=>s.parts[i]+=m*v); const q=j.emp*t.w/t.all; g+=q*(1-t.c)*t.all*t.W; n+=q*t.n}
  s.taskSave=a/b; s.parts=s.parts.map(v=>v/b); s.evenLoss=p.loss+g/n; s.bill=B*2080; s.emp=E;
  return {jobs:J,s};
}
if(typeof module!=='undefined')module.exports={DEFAULTS,run,taskCost};

// Spending the savings: cheaper output is bought more, and total spending settles where all today's hours are worked.
function economy(r,eta){const e=Math.abs(eta-1)<1e-4?1.0001:eta;let B=0,E=0,I=0,H=0;for(const j of r.jobs){B+=j.emp*j.wage;E+=j.emp}
  for(const j of r.jobs)I+=j.emp*j.wage/B*j.P**(1-e); const PI=I**(1/(1-e));
  for(const j of r.jobs)H+=j.emp*j.hoursUnit*(j.P/PI)**-e; const real=E/H;let move=0;
  for(const j of r.jobs){j.after=j.hoursUnit*(j.P/PI)**-e*real;move+=j.emp*Math.max(0,1-j.after)}
  return {real,move,share:move/E}}
if(typeof module!=='undefined')module.exports.economy=economy;
