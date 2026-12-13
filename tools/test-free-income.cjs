// Regression scenarios for the production calculation, using synthetic snapshots.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../app.js'), 'utf8');
const between = (a,b) => source.slice(source.indexOf(a), source.indexOf(b));
const code = between('function dayNum(', 'function prettyDay(') +
  between('function packsDelivered(', 'function currentSnapshot(') +
  between('function recomputeFree(', 'function freeCell(');
const item = 'Taming Manuals';
const snapshot = (day, have, packs={}) => ({day:'2026-10-'+String(day).padStart(2,'0'), have, packs});
function rate(history, contents={}, name=item, today) {
  const day = today || new Date(Date.parse(history.at(-1).day)+86400000).toISOString().slice(0,10);
  const context = {HIST:history, D:{contents}, FREE_M:{}, FREE_MIN_DAYS:3,
    todayKey:()=>day, FREE_WINDOW_DAYS:90, HIST_SPAN:0, HIST_SINCE:'', n:v=>Number(v)||0};
  vm.createContext(context);
  vm.runInContext(code+';recomputeFree()',context);
  return context.FREE_M[name];
}
function close(actual, expected) { assert.ok(Math.abs(actual-expected)<1e-10, `${actual} != ${expected}`); }
const seq = values => values.map((v,i)=>snapshot(i+1,{[item]:v}));
close(rate(seq([10,12,15,17])).rate, 7/3);
assert.equal(rate(seq([10,12,15])), undefined); // No measured figure before three elapsed days.
close(rate([snapshot(1,{[item]:10}),snapshot(7,{[item]:22})]).rate,2); // Missing dates still count.
close(rate(seq([10,12,5,7])).rate,4/3); // Spending does not fabricate the unobserved income.
const contents={1:{[item]:100},2:{[item]:20}};
close(rate([snapshot(1,{[item]:10},{1:2}),snapshot(4,{[item]:10},{})],contents).rate,0);
close(rate([snapshot(1,{[item]:10},{1:2}),snapshot(4,{[item]:16},{})],contents).rate,2);
close(rate([snapshot(1,{[item]:100},{1:2}),snapshot(4,{[item]:1},{})],contents).rate,0);
close(rate([snapshot(1,{[item]:10},{1:2}),snapshot(4,{[item]:36},{2:1})],contents).rate,2);
close(rate([snapshot(1,{[item]:10}),snapshot(4,{[item]:116},{1:1})],contents).rate,2);
for(const speed of ['General Speedups','Training Speedups','Construction Speedups','Research Speedups','Healing Speedups','Expert Skill Learning Speedups']) {
  const h=[snapshot(1,{[speed]:10}),snapshot(4,{[speed]:15},{1:1})];
  close(rate(h,{1:{[speed]:48}},speed).rate,1); // 5 days gained, 2 purchased, 3 free / 3 days.
}
const measured=rate(seq([10,12,15,17]));
assert.equal(measured.earned,7);
assert.equal(measured.span,3);
assert.equal(measured.since,'2026-10-01');
assert.equal(measured.until,'2026-10-04');
// The last completed UTC day is the cutoff, including days without a recorded gain.
const fifth='2026-10-05';
close(rate(seq([10,12,15,17,200]),{},item,fifth).rate,7/3);
close(rate(seq([10,12,15,17,2]),{},item,fifth).rate,7/3);
close(rate(seq([10,12,15,17]),{},item,'2026-10-07').rate,7/5);
assert.equal(rate(seq([10,12,15,17]),{},item,'2026-10-04'),undefined);
assert.equal(rate(seq([10,12,15,17]),{},item,'2027-02-01'),undefined);
const paid=[snapshot(1,{[item]:10}),snapshot(4,{[item]:16}),snapshot(5,{[item]:122},{1:1})];
close(rate(paid,contents,item,fifth).rate,2);
close(rate(paid,contents,item,'2026-10-06').rate,3);
const crystals='Refined Fire Crystals';
const bag=[0,30,55,55,55,55,55,55,57].map((v,i)=>snapshot(i+1,{[crystals]:v}));
close(rate(bag,{},crystals,'2026-10-09').rate,55/7);
close(rate(bag,{},crystals,'2026-10-10').rate,57/8);
console.log('Free income, completed UTC days and explanation fields passed.');

// Cross the UTC boundary inside the save debounce, while it is already tomorrow in Mauritius.
let now=Date.parse('2026-10-05T23:59:59.850Z');
class Clock extends Date {
  constructor(...args) { super(...(args.length ? args : [now])); }
  static now() { return now; }
}
const pending=new Map(), saved=[];
const ctx={
  Date:Clock, HIST:[], HIST_OK:true, U:{id:'test'}, uPacks:{}, n:Number,
  D:{items:[{name:crystals,have:55}],settings:{next_svs:'2026-10-20'}},
  queue:(k,fn)=>pending.set(k,fn), SB:{from:()=>({upsert:row=>saved.push(row)})}
};
vm.runInNewContext(between('function todayKey(', 'function prettyDay(')+
  between('function packCounts(', 'function recomputeFree(')+
  between('function noteSnapshot(', 'var projectionTimer')+
  between('function svsInfo(', 'function renderSvsWarn('),ctx);
ctx.noteSnapshot();
assert.equal(ctx.days(),15);
now+=150;
ctx.D.items[0].have=57;
ctx.noteSnapshot();
assert.equal(ctx.days(),14);
pending.forEach(save=>save());
assert.deepEqual(saved.map(row=>[row.day,row.have[crystals]]),[['2026-10-05',55],['2026-10-06',57]]);
console.log('UTC countdown and pending snapshots across midnight passed.');
