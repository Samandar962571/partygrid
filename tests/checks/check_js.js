'use strict';
const fs=require('node:fs');
const path=require('node:path');
const {spawnSync}=require('node:child_process');
const acorn=require('acorn');
const {web}=require('./_js_helpers.js');

function list(dir) {
  let out=[];
  for(const item of fs.readdirSync(dir,{withFileTypes:true})){
    const full=path.join(dir,item.name);
    if(item.isDirectory())out=out.concat(list(full));
    else if(/\.m?js$/.test(item.name))out.push(full);
  }
  return out;
}
const files=list(web);
for(const name of ['bundles/modern-games.js','bundles/tv-games.js','app.js','tv.js']){
  if(!fs.existsSync(path.join(web,name)))throw Error('Missing JS build output: '+name+' (run scripts/build_assets.py)');
}
for(const filename of files){
  const result=spawnSync(process.execPath,['--check',filename],{encoding:'utf8'});
  if(result.status!==0)throw Error('JS syntax check failed: '+filename+'\n'+result.stderr);
}
const legacy=files.filter(f=>f===path.join(web,'tv.js')||f===path.join(web,'bundles','tv-games.js')||f.startsWith(path.join(web,'games','legacy')+path.sep));
for(const filename of legacy){
  try{acorn.parse(fs.readFileSync(filename,'utf8'),{ecmaVersion:5,sourceType:'script'})}
  catch(err){throw Error('ES5 TV syntax check failed: '+filename+' '+err.message)}
}
console.log('Syntax PASS:',files.length,'JavaScript files;',legacy.length,'ES5 legacy-TV sources/bundles.');
