export const SHAPES = { A: 'tri', B: 'star', C: 'circle', D: 'square' };
export const PORTS = ['A', 'B', 'C', 'D'];
export const PORT_OPS = ['wave', 'spin', 'light'];
export const DEV_OF = { wave: 'servo', spin: 'motor', light: 'light' };
export const OPS2 = { wave:[1,3,1], spin:[1,3,1], fwd:[1,3,1], back:[1,3,1], left:null, right:null, light:[0,5,0], wait:[1,3,1], repeat:[2,4,2] };
const OPS = OPS2;
const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k), integer=Number.isInteger;
export function expand2(doc) {
 if (!doc || typeof doc!=='object' || Array.isArray(doc) || !own(doc,'prog')) return {ok:false,code:'bad_json'};
 if(doc.v!==2)return {ok:false,code:'bad_version'};
 if(!Array.isArray(doc.prog))return {ok:false,code:'bad_json'};
 if(!doc.prog.length)return {ok:false,code:'empty'};
 const ids=new Set();let count=0,err=null;
 function check(b,inside){
  if(!b||typeof b!=='object'||Array.isArray(b)){err='bad_json';return [];}
  const op=b.op;if(!own(OPS,op)){err='bad_op';return [];}
  if(!integer(b.id)||b.id<0||b.id>999){err='bad_arg';return [];}
  if(ids.has(b.id)){err='dup_id';return [];} ids.add(b.id);count++;
  if(['wave','spin','light'].includes(op)&&!['A','B','C','D'].includes(b.port)){err='bad_port';return [];}
  const r=OPS[op], n=r?(own(b,'n')?b.n:r[2]):0;
  if(r&&(!integer(n)||n<r[0]||n>r[1])){err='bad_arg';return [];}
  if(op==='repeat'){
   if(inside){err='nested_repeat';return [];}
   if(!Array.isArray(b.body)||!b.body.length){err='empty_repeat';return [];}
   if(b.body.length>6){err='too_many_blocks';return [];}
   let body=[];for(const child of b.body){body.push(...check(child,true));if(err)return [];}
   const out=[];for(let i=0;i<n;i++)out.push(...body);return out;
  }
  return [[b.id,op,['wave','spin','light'].includes(op)?b.port:'',n]];
 }
 const steps=[];for(const b of doc.prog){steps.push(...check(b,false));if(err)return {ok:false,code:err};}
 if(count>12)return {ok:false,code:'too_many_blocks'};return {ok:true,steps};
}
export function duration(step){const op=step[1],n=step[3];return op==='left'||op==='right'?600:op==='light'?300:1000*n;}
export function mismatches(steps,ports){const out=[];for(const s of steps){const expected=s[1]==='wave'?'servo':s[1]==='spin'?'motor':s[1]==='light'?'light':null;if(expected&&ports[s[2]]!==expected)out.push(s[0]);}return out;}
