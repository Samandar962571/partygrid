/* Real Canvas plus simulated TV/browser DOM. Does not require physical TV. */
const fs=require('fs'),vm=require('vm'),{createCanvas}=require('@napi-rs/canvas');
const {fixture,source,assertVisiblePixels}=require('./_js_helpers');
const states=fixture('pg_v7_states.json');
const board=createCanvas(960,540),els={};
function el(id){if(!els[id]){if(id==='board'){els[id]=board;board.style={};board.hidden=false;return board}els[id]={id,style:{},dataset:{},innerHTML:'',textContent:'',value:'',hidden:false,disabled:false,options:[],tagName:'BUTTON',classList:{toggle(){},add(){},remove(){}},querySelectorAll(){return[]},addEventListener(){},appendChild(x){this.options.push(x)},focus(){},setAttribute(){},offsetWidth:50,offsetHeight:50}}return els[id]}
let context={console,Date,Math,JSON,Number,Array,Object,String,encodeURIComponent,location:{protocol:'http:',host:'192.168.1.7:8765',hostname:'192.168.1.7'},document:{getElementById:el,createElement:el,documentElement:{},getElementsByTagName(){return[]}},setTimeout(){},localStorage:{getItem(){return null},setItem(){}},XMLHttpRequest:function(){},innerWidth:1000,innerHeight:700};context.window=context;context.globalThis=context;vm.createContext(context);
for(const script of ['bundles/tv-games.js'])vm.runInContext(source(script),context,{filename:script});
let tv=source('tv.js');tv=tv.replace("text('connection','TV mode ready');","window.__test=function(state,q){S=state;qualitySet(q);render();frame();if($('error').textContent)throw Error($('error').textContent)};text('connection','TV mode ready');");vm.runInContext(tv,context,{filename:'tv.js'});
for(const [mode,state] of Object.entries(states)){
 context.__test(state,'potato');assertVisiblePixels(board,'TV potato '+mode);
 context.__test(state,'high');assertVisiblePixels(board,'TV high '+mode);
 console.log('TV RENDER PASS',mode);
}
