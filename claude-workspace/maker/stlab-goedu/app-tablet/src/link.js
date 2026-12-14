export function initialState(){return {conn:'off',hello:null,ports:[],running:false,stepId:null,err:null};}
export function reduce(state,msg){switch(msg.t){
 case'open':return {...state,conn:'connecting'};
 case'hello':{const hello={...msg,kind:msg.kind||'car'};const ports=msg.ports||[];return {...state,conn:'on',hello:{...hello,ports},ports};}
 case'ports':return {...state,ports:msg.ports||[],hello:state.hello?{...state.hello,ports:msg.ports||[]}:null};
 case'started':return {...state,running:true,armed:false,err:null};
 case'step':return {...state,stepId:msg.id};
 case'done':return {...state,running:false,stepId:null,...(msg.armed!==undefined?{armed:!!msg.armed}:{})};
 case'stopped':return {...state,running:false,stepId:null,armed:false};
 case'event':return {...state,lastEvent:{port:msg.port,run:!!msg.run,at:Date.now()}};
 case'err':return {...state,err:{code:msg.code,msg:msg.msg},running:false,armed:false};
 case'close':return {...state,conn:'off',running:false,stepId:null,armed:false};
 default:return state;}}
export function msgHello(){return JSON.stringify({t:'hello'});}
export function msgStop(){return JSON.stringify({t:'stop'});}
export function msgRun(doc){const m={t:'run',v:doc.v,prog:doc.prog};if(doc.v===3||doc.v===4)m.on=doc.on||[];return JSON.stringify(m);}
