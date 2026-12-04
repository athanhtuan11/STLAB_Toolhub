import { SHAPES } from './proto2.js';
export const LEVEL_MAX={1:8,2:8,3:12};
export const MODELS=[
{id:'car',name:'Xe lập trình',kind:'car',ports:null,img:'model-car.jpg'},
{id:'car2',name:'Xe lắp ghép',kind:'brain',ports:{A:'motor',B:'motor'},img:'model-car2.jpg'},
{id:'dog',name:'Cún vẫy đuôi',kind:'brain',ports:{A:'servo',B:'light'},img:'model-dog.jpg'},
{id:'fan',name:'Quạt và đèn',kind:'brain',ports:{A:'motor',B:'light'},img:'model-fan.jpg'}];
export function palette(id,level){const m=MODELS.find(x=>x.id===id);if(!m)return [];if(id==='car')return level===1?['fwd','back','left','right'].map(op=>({op})):['fwd','back','left','right','repeat','sound','eye'].map(op=>({op}));let a=[];if(id==='car2')return level===1?['fwd','back','left','right'].map(op=>({op})):['fwd','back','left','right','repeat','wait'].map(op=>({op}));else for(const [port,dev] of Object.entries(m.ports))a.push({op:dev==='servo'?'wave':dev==='motor'?'spin':'light',port});a.push({op:'wait'});if(level>1)a.push({op:'repeat'});return a;}
export function buildDoc2(strip){let id=0;function map(list){return list.map(b=>{const x={id:id++,op:b.op};if(['wave','spin','light'].includes(b.op))x.port=b.port;if(b.op!=='left'&&b.op!=='right'&&b.n!==undefined)x.n=b.n;if(b.op==='repeat')x.body=map(b.body||[]);return x;});}return {v:2,prog:map(strip)};}
export function countBlocks2(strip){return strip.reduce((n,b)=>n+1+(b.op==='repeat'?countBlocks2(b.body||[]):0),0);}
export function canAdd2(strip,b,id,level,intoRepeat=false){if(countBlocks2(strip)>=LEVEL_MAX[level]||!palette(id,level).some(x=>x.op===b.op&&x.port===b.port))return false;if(intoRepeat){const r=strip.at(-1);if(!r||r.op!=='repeat'||b.op==='repeat'||(r.body||[]).length>=6)return false;}return true;}
export function modelStatus(model,hello){if(!hello)return {state:'off',missing:[]};if(model.kind==='car')return {state:(hello.kind||'car')==='car'?'ready':'wrong',missing:[]};if((hello.kind||'car')!=='brain')return {state:'wrong',missing:[]};const missing=Object.entries(model.ports).filter(([p,d])=>!(hello.ports||[]).some(x=>x.p===p&&x.dev===d)).map(([p])=>p);return {state:missing.length?'wrong':'ready',missing};}
const t=(id,title,level,target)=>({id,title,level,target});
export const CHALLENGES={
car:[t('car-1','Chạy thẳng rồi rẽ trái',1,[{op:'fwd'},{op:'left'}]),t('car-2','Lùi rồi tiến',1,[{op:'back'},{op:'fwd'}]),t('car-3','Tiến hai lần',2,[{op:'fwd',n:2},{op:'sound'}])],
car2:[t('car2-1','Tiến rồi rẽ phải',1,[{op:'fwd'},{op:'right'}]),t('car2-2','Lùi rồi tiến',1,[{op:'back'},{op:'fwd'}]),t('car2-3','Chạy và chờ',2,[{op:'fwd'},{op:'wait'}])],
dog:[t('dog-1','Cún vẫy rồi bật đèn',1,[{op:'wave',port:'A'},{op:'light',port:'B'}]),t('dog-2','Cún vẫy rồi chờ',1,[{op:'wave',port:'A'},{op:'wait'}]),t('dog-3','Lặp vẫy và chờ',2,[{op:'repeat',n:2,body:[{op:'wave',port:'A'},{op:'wait'}]},{op:'light',port:'B'}])],
fan:[t('fan-1','Quay quạt rồi bật đèn',1,[{op:'spin',port:'A'},{op:'light',port:'B'}]),t('fan-2','Bật đèn rồi chờ',1,[{op:'light',port:'B'},{op:'wait'}]),t('fan-3','Lặp quay rồi chờ',2,[{op:'repeat',n:2,body:[{op:'spin',port:'A'},{op:'wait'}]},{op:'light',port:'B'}])]};
function eq(a,b){if(!a||!b||a.op!==b.op||a.port!==b.port)return false;const d={wave:1,spin:1,fwd:1,back:1,left:0,right:0,light:0,sound:0,eye:0,wait:1,repeat:2};if(a.op!=='left'&&a.op!=='right'&&(a.n??d[a.op])!==(b.n??d[b.op]))return false;if(a.op==='repeat'){if((a.body||[]).length!==(b.body||[]).length)return false;return a.body.every((x,i)=>eq(x,b.body[i]));}return true;}
export function checkChallenge(strip,target){const marks=target.map((b,i)=>!!strip[i]&&eq(strip[i],b));return {marks,done:strip.length===target.length&&marks.every(Boolean)};}

