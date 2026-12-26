const fs=require('fs'),vm=require('vm'),{createCanvas}=require('@napi-rs/canvas');
const {fixture,source,assertVisiblePixels}=require('./_js_helpers');
const states=fixture('pg_v7_states.json');
const html=source('index.html'),ids=[...html.matchAll(/id="([^"]+)"/g)].map(m=>m[1]),elements={};
const board=createCanvas(960,540);board.style={};board.hidden=false;board.setPointerCapture=()=>{};board.hasPointerCapture=()=>false;board.getBoundingClientRect=()=>({width:960,height:540,left:0,top:0});
function make(id){if(!elements[id])elements[id]={id,style:{setProperty(){}},dataset:{},classList:{toggle(){},remove(){},add(){}},value:id==='rounds'?'3':'',textContent:'',innerHTML:'',hidden:false,addEventListener(){},querySelectorAll(){return[]},setAttribute(){},removeAttribute(){},append(){},after(){},focus(){},getBoundingClientRect(){return{width:100,height:100,left:0,top:0}},clientWidth:960,clientHeight:540,showModal(){this.open=true},close(){this.open=false}};return elements[id]}
ids.forEach(make);elements.board=board;
const storage={getItem(){return null},setItem(){}};
const ctx={console,Math,Date,performance,JSON,Set,Map,Array,Object,Number,String,URLSearchParams,localStorage:storage,sessionStorage:storage,navigator:{maxTouchPoints:0,getGamepads:()=>[]},location:{search:'',protocol:'http:',hostname:'192.168.1.7',origin:'http://192.168.1.7:8765'},matchMedia:()=>({matches:false}),document:{getElementById:id=>elements[id]||null,createElement:()=>make('dynamic'),querySelectorAll:()=>[],body:make('body'),documentElement:make('html'),addEventListener(){}},requestAnimationFrame(){},setInterval(){},setTimeout(){},fetch:()=>new Promise(()=>{}),window:null,scrollY:0};ctx.window=ctx;ctx.globalThis=ctx;ctx.addEventListener=()=>{};ctx.scrollTo=()=>{};ctx.clearTimeout=()=>{};ctx.innerHeight=540;ctx.innerWidth=960;vm.createContext(ctx);
for(const file of ['bundles/modern-games.js','local_p2p.js','client_core.js','party_fx.js','app.js','v7_ui.js'])vm.runInContext(source(file),ctx,{filename:file});
vm.runInContext('window.__test = function(s){catalog=s.catalog; S=s;prevPhase="";render();drawBoard(performance.now());V7UI.update(S)}',ctx);
for(const [mode,s] of Object.entries(states)){ctx.__test(s);assertVisiblePixels(board,'main '+mode);console.log('MAIN RENDER PASS',mode)}
for(const [mode,s] of Object.entries(fixture('pg_v7_phones.json'))){ctx.__test(s);if(!board.hidden)throw Error('Shared phone shows board '+mode);console.log('PHONE CONTROLLER PASS',mode)}
for(const [mode,s] of Object.entries(fixture('pg_v7_individuals.json'))){ctx.__test(s);if(board.hidden)throw Error('Individual player has no board '+mode);assertVisiblePixels(board,'individual '+mode);console.log('INDIVIDUAL RENDER PASS',mode)}
