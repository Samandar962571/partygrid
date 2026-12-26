'use strict';
const fs=require('node:fs');
const path=require('node:path');
const os=require('node:os');
const root=path.resolve(__dirname,'../..');
const web=path.join(root,'web');
const artifacts=path.join(process.env.PARTYGRID_TEST_ARTIFACTS || os.tmpdir(),'partygrid-checks');
function fixture(file){return JSON.parse(fs.readFileSync(path.join(artifacts,file),'utf8'))}
function source(file){return fs.readFileSync(path.join(web,file.replace(/^\//,'')),'utf8')}
function assertVisiblePixels(board,what) {
  const c=board.getContext('2d'),w=Math.max(1,board.width),h=Math.max(1,board.height);
  const data=c.getImageData(0,0,w,h).data;
  let visible=0,nonuniform=0;
  for(let i=0;i<data.length;i+=Math.max(4,Math.floor(data.length/4000/4)*4)){
    if(data[i+3]!==0)visible++;
    if(data[i]!==data[0]||data[i+1]!==data[1]||data[i+2]!==data[2])nonuniform++;
  }
  if(visible<10||nonuniform<3)throw Error('Blank or entirely uniform Canvas: '+what);
}
module.exports={root,web,artifacts,fixture,source,assertVisiblePixels};
