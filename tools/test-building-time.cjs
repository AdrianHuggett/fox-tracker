/* Pure calculation checks: partial stages, saved legacy plans, and bonus units. */
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const root=path.resolve(__dirname,'..'),ctx={window:{}};
for(const file of ['buildings-data.js','buildings.js'])vm.runInNewContext(fs.readFileSync(path.join(root,file),'utf8'),ctx);
const api=ctx.window.FOXBuildings,buildings=ctx.window.FOX_BUILDING_DATA.buildings;
assert.equal(buildings.reduce((n,b)=>n+b.steps.length,0),395);
for(const b of buildings){assert.equal(b.steps.length,50-b.start);for(const s of b.steps)assert.ok(Number.isSafeInteger(s.seconds)&&s.seconds>0);}
let result=api.calculate([{id:'furnace',from:0,to:5}]);
assert.equal(result.baseSeconds,35*86400);assert.equal(result.seconds,result.baseSeconds);assert.equal(result.fc,660);
result=api.calculate([{id:'furnace',from:1,to:3}],{speed:100,reduction:20});
assert.equal(result.baseSeconds,14*86400);assert.equal(result.seconds,14*86400*.4);assert.equal(api.duration(result.seconds),'5d 14h 24m');
assert.equal(api.calculate([{id:'command-center',from:0,to:1}]).seconds,20*3600+9*60+30);
assert.equal(api.duration(30),'0d 0h 1m');assert.equal(api.duration(86400),'1d 0h 0m');
assert.equal(api.calculate([{id:'war-academy',from:5,to:6}]).baseSeconds,86400+19*3600+12*60);
assert.equal(api.calculate([{id:'furnace',from:0,to:51}]).seconds,0);
assert.equal(api.calculate([{id:'furnace',from:0,to:1},{id:'furnace',from:0,to:1}]).seconds,7*86400);
assert.equal(api.modifiers({speed:-5,reduction:Infinity}).speed,0);assert.equal(api.modifiers({reduction:200}).reduction,99);
const plan=[{id:'furnace',from:35,to:40},{id:'infantry-camp',from:35,to:40},{id:'lancer-camp',from:35,to:40},{id:'marksman-camp',from:35,to:40},{id:'embassy',from:30,to:35}];
result=api.calculate(plan);assert.equal(result.fc,2808);assert.equal(result.rfc,301);
const noUpgrade={id:'furnace',from:50,to:50};
const zero=api.calculate([noUpgrade],{speed:100,reduction:20});
assert.equal(zero.rows.length,1);
assert.deepEqual([zero.fc,zero.rfc,zero.baseSeconds,zero.seconds,zero.points], [0,0,0,0,0]);
const mixed=api.calculate([noUpgrade,...plan.slice(1)]);
const active=api.calculate(plan.slice(1));
assert.deepEqual([mixed.fc,mixed.rfc,mixed.seconds,mixed.points], [active.fc,active.rfc,active.seconds,active.points]);
assert.equal(api.clean([{id:'furnace',from:40,to:39}]).length,0);
console.log('PASS: 395 stages, base times, partial upgrades, bonuses, rounding, legacy plans. Example plan: '+api.duration(result.seconds));
