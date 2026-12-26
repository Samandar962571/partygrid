'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
function node(){return {hidden:true,textContent:'',children:[],classList:{toggle(){}},style:{setProperty(){}},appendChild(e){this.children.push(e)},replaceChildren(){this.children=[]}}}
const elems=Object.fromEntries(['fx-round-banner','fx-banner-title','fx-banner-kicker','fx-confetti'].map(k=>[k,node()]));
const settings={};
let timers=0;
const ctx={window:null,document:{getElementById:k=>elems[k],createElement:node,hidden:false},setTimeout(){return ++timers},clearTimeout(){},localStorage:{getItem(k){return settings[k]??null}},matchMedia:q=>({matches:q.includes('pointer')})};
ctx.window=ctx;vm.createContext(ctx);vm.runInContext(fs.readFileSync(path.join(__dirname,'../web/party_fx.js'),'utf8'),ctx);
const fx=ctx.V12FX,state={round_id:'one',phase:'playing',mode:'race'};
fx.update(state);assert.equal(elems['fx-round-banner'].hidden,false);
let previous=timers;fx.update(state);assert.equal(timers,previous,'same round should not re-trigger intro');
fx.update({...state,phase:'results'});assert.equal(elems['fx-confetti'].children.length,12);
previous=timers;fx.update({...state,phase:'results'});assert.equal(timers,previous);
ctx.PG_REDUCED_MOTION=true;fx.update({...state,round_id:'two',phase:'results'});assert.equal(elems['fx-confetti'].children.length,0);
ctx.PG_REDUCED_MOTION=false;settings['pg-quality']='potato';fx.update({...state,round_id:'three',phase:'results'});assert.equal(elems['fx-confetti'].children.length,0);
settings['pg-quality']='high';fx.update({...state,round_id:'four',phase:'results',controller:true});assert.equal(elems['fx-confetti'].children.length,0);
settings['pg-game-effects']='false';fx.update({...state,round_id:'five'});assert.equal(elems['fx-round-banner'].hidden,true);
fx.reset();assert.equal(elems['fx-confetti'].children.length,0);
console.log('V12.1 optional presentation, repeat suppression, mobile particle cap and reduced-motion guards PASS.');
