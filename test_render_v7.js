/* Real Canvas plus simulated TV/browser DOM. Does not require physical TV. */
const fs=require('fs'),vm=require('vm'),{createCanvas}=require('@napi-rs/canvas');
const states=JSON.parse(fs.readFileSync('/tmp/pg_v7_states.json'));
const board=createCanvas(960,540),els={};
function el(id){if(!els[id]){if(id==='board'){els[id]=board;board.style={};board.hidden=false;return board}els[id]={id,style:{},dataset:{},innerHTML:'',textContent:'',value:'',hidden:false,disabled:false,options:[],tagName:'BUTTON',classList:{toggle(){},add(){},remove(){}},querySelectorAll(){return[]},addEventListener(){},appendChild(x){this.options.push(x)},focus(){},setAttribute(){},offsetWidth:50,offsetHeight:50}}return els[id]}
let context={console,Date,Math,JSON,Number,Array,Object,String,encodeURIComponent,location:{protocol:'http:',host:'192.168.1.7:8765',hostname:'192.168.1.7'},document:{getElementById:el,createElement:el,documentElement:{},getElementsByTagName(){return[]}},setTimeout(){},localStorage:{getItem(){return null},setItem(){}},XMLHttpRequest:function(){},innerWidth:1000,innerHeight:700};context.window=context;context.globalThis=context;vm.createContext(context);
for(const script of ['v7_party.js','v7_table.js','v7_sports.js','v8_table.js','v8_stack.js','v8_bump.js'])vm.runInContext(fs.readFileSync('web/'+script,'utf8'),context,{filename:script});
let tv=fs.readFileSync('web/tv.js','utf8');tv=tv.replace("text('connection','TV mode ready');","window.__test=function(state,q){S=state;qualitySet(q);render();frame();if($('error').textContent)throw Error($('error').textContent)};text('connection','TV mode ready');");vm.runInContext(tv,context,{filename:'tv.js'});
for(const [mode,state] of Object.entries(states)){
 context.__test(state,'potato');
 context.__test(state,'high');
 if(['cards','bingo','ludo','stack','bump'].includes(mode)){
  const thumb=createCanvas(480,270);thumb.getContext('2d').drawImage(board,0,0,480,270);fs.writeFileSync('web/thumb-'+mode+'.png',thumb.toBuffer('image/png'));
 }
 console.log('TV RENDER PASS',mode);
}
