/* PartyGrid V14 original flat arcade visual kit. ES5 and Canvas-only. */
(function(root){
'use strict';
var TAU=Math.PI*2,W=960,H=540;
function clamp(v,a,b){return Math.max(a,Math.min(b,v))}
function rect(c,x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h)}
function round(c,x,y,w,h,r,fill,stroke,sw){if(w<=0||h<=0)return;r=clamp(r,0,Math.min(w,h)/2);c.beginPath();c.moveTo(x+r,y);c.lineTo(x+w-r,y);c.quadraticCurveTo(x+w,y,x+w,y+r);c.lineTo(x+w,y+h-r);c.quadraticCurveTo(x+w,y+h,x+w-r,y+h);c.lineTo(x+r,y+h);c.quadraticCurveTo(x,y+h,x,y+h-r);c.lineTo(x,y+r);c.quadraticCurveTo(x,y,x+r,y);c.closePath();if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=sw||1;c.stroke()}}
function circle(c,x,y,r,fill,stroke,sw){if(!(r>0))return;c.beginPath();c.arc(x,y,r,0,TAU);if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=sw||1;c.stroke()}}
function ellipse(c,x,y,rx,ry,fill,stroke,sw){if(!(rx>0&&ry>0))return;c.beginPath();if(c.ellipse)c.ellipse(x,y,rx,ry,0,0,TAU);else{c.save();c.translate(x,y);c.scale(rx,ry);c.arc(0,0,1,0,TAU);c.restore()}if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=sw||1;c.stroke()}}
function line(c,pts,col,sw){if(!pts||pts.length<2)return;c.beginPath();for(var i=0;i<pts.length;i++){if(i)c.lineTo(pts[i][0],pts[i][1]);else c.moveTo(pts[i][0],pts[i][1])}c.strokeStyle=col;c.lineWidth=sw||2;c.lineJoin='round';c.lineCap='round';c.stroke()}
function poly(c,pts,fill,stroke,sw){if(!pts||pts.length<2)return;c.beginPath();for(var i=0;i<pts.length;i++){if(i)c.lineTo(pts[i][0],pts[i][1]);else c.moveTo(pts[i][0],pts[i][1])}c.closePath();if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=sw||1;c.stroke()}}
function text(c,t,x,y,size,col,align,weight){c.font=(weight||800)+' '+(size||16)+'px Arial,sans-serif';c.textAlign=align||'center';c.textBaseline='middle';c.fillStyle=col||'#fff';c.fillText(String(t==null?'':t),x,y)}
function bg(c,a,b){var g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,a);g.addColorStop(1,b||a);rect(c,0,0,W,H,g)}
function chip(c,t,x,y,w,fill,col,size){var sz=size||16;w=w||Math.min(900,String(t).length*sz*.64+24);round(c,x-w/2,y-17,w,34,16,fill||'#111a31','#ffffff36',1.2);text(c,t,x,y,sz,col||'#fff')}
function calm(){return root.PG_REDUCED_MOTION===true||root.PG_EFFECT_BUDGET===false||root.PG_VISUAL_CALM===true}
function mascot(c,p,x,y,size,you,t){if(!p||p.alive===false||!isFinite(x)||!isFinite(y))return;var r=size/2,col=p.color||'#35cee5';y-=calm()?0:Math.sin((t||0)*6+(String(p.id||'p').charCodeAt(0)||0))*.9;ellipse(c,x,y+r*.72,r*.9,r*.3,'#11172c46');if(you)round(c,x-r-4,y-r-4,size+8,size+8,r*.62,null,'#ffe69a',3);round(c,x-r,y-r,size,size,r*.56,col,'#f5fbff',3);round(c,x-r*.65,y-r*.73,size*.65,size*.12,r*.1,'#ffffff50');circle(c,x-r*.34,y-r*.15,r*.26,'#fff');circle(c,x+r*.34,y-r*.15,r*.26,'#fff');circle(c,x-r*.30,y-r*.1,r*.116,'#1b2441');circle(c,x+r*.38,y-r*.1,r*.116,'#1b2441');line(c,[[x-r*.32,y+r*.28],[x-r*.12,y+r*.44],[x+r*.12,y+r*.44],[x+r*.32,y+r*.28]],'#212943',Math.max(2,r*.11));circle(c,x-r*.67,y+r*.18,r*.09,'#ffffff70');circle(c,x+r*.67,y+r*.18,r*.09,'#ffffff70');var name=String(p.name||'Player').slice(0,14);c.font='bold 14px Arial';var w=Math.min(154,Math.max(48,c.measureText(name).width+16));var xx=clamp(x,w/2+4,W-w/2-4),yy=clamp(y-r-15,11,H-12);round(c,xx-w/2,yy-10,w,20,9,'#161c30d5');text(c,name,xx,yy,13,'#fff')}
function position(p,positions){var v=positions&&positions[p.id];return v&&isFinite(v.x)&&isFinite(v.y)?v:p}
function burst(c,x,y,r,n,color,phase){if(calm())n=Math.min(n,3);n=clamp(n,0,12);for(var i=0;i<n;i++){var a=i*TAU/Math.max(1,n)+(phase||0);circle(c,x+Math.cos(a)*r,y+Math.sin(a)*r,2.5+(i%3),color||'#ffdc66')}}
function register(mode,fn){root.PGVisualRenderers=root.PGVisualRenderers||{};root.PGVisualRenderers[mode]={draw:fn}}
root.PGVisualRenderers=root.PGVisualRenderers||{};
root.PGArt={W:W,H:H,clamp:clamp,rect:rect,round:round,circle:circle,ellipse:ellipse,line:line,poly:poly,text:text,bg:bg,chip:chip,calm:calm,mascot:mascot,position:position,burst:burst,register:register};
})(typeof globalThis!=='undefined'?globalThis:this);
