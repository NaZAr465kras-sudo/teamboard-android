// Minimaler Firebase-Ersatz (compat-API) für Browser-Tests ohne Netz.
(function(){
const store={};            // coll -> {id:data}
const subs=[];             // aktive onSnapshot-Abos
const users={};            // email -> password
let cur=null;
const listeners=[];
const clone=o=>JSON.parse(JSON.stringify(o,(k,v)=>v===undefined?null:v));
const snap=(c,id,d)=>({id,exists:d!==undefined,data:()=>d===undefined?undefined:clone(d),metadata:{hasPendingWrites:false}});
const col=c=>(store[c]=store[c]||{});
const notify=c=>subs.filter(s=>s.c===c).forEach(s=>s.run());
function query(c,o={}){const q={
  where(f,op,v){return query(c,{...o,w:[f,op,v]})},orderBy(f,dir){return query(c,{...o,ob:[f,dir]})},limit(n){return query(c,{...o,lim:n})},
  _docs(){let a=Object.entries(col(c)).map(([id,d])=>({id,d}));if(o.w){const[f,op,v]=o.w;a=a.filter(x=>op===">="?x.d[f]>=v:x.d[f]==v)}
    if(o.ob){const[f,dir]=o.ob;a.sort((x,y)=>(x.d[f]>y.d[f]?1:x.d[f]<y.d[f]?-1:0)*(dir==="desc"?-1:1))}if(o.lim)a=a.slice(0,o.lim);return a},
  get(){return Promise.resolve({docs:q._docs().map(x=>snap(c,x.id,x.d)),empty:!q._docs().length})},
  onSnapshot(cb){const prev=new Set();const s={c,run(){const docs=q._docs().map(x=>snap(c,x.id,x.d));const ch=docs.filter(d=>!prev.has(d.id)).map(doc=>({type:"added",doc}));docs.forEach(d=>prev.add(d.id));cb({docs,empty:!docs.length,docChanges:()=>ch})}};subs.push(s);setTimeout(()=>s.run(),0);return()=>{const i=subs.indexOf(s);if(i>=0)subs.splice(i,1)}},
  doc(id){return{id,onSnapshot(cb,err){const s={c,run(){cb(snap(c,id,col(c)[id]))}};subs.push(s);setTimeout(()=>s.run(),0);return()=>{const i=subs.indexOf(s);if(i>=0)subs.splice(i,1)}},get:()=>Promise.resolve(snap(c,id,col(c)[id])),set:(d,opt)=>{col(c)[id]=opt&&opt.merge?{...(col(c)[id]||{}),...clone(d)}:clone(d);notify(c);return Promise.resolve()},
    update:d=>{if(!col(c)[id])return Promise.reject({code:"not-found"});Object.assign(col(c)[id],clone(d));notify(c);return Promise.resolve()},delete:()=>{delete col(c)[id];notify(c);return Promise.resolve()}}},
  add(d){const id="a"+Math.random().toString(36).slice(2,10);col(c)[id]=clone(d);notify(c);return Promise.resolve({id})}};return q}
const mkAuth=()=>{let me=null;const a={
  get currentUser(){return me},
  onAuthStateChanged(f){setTimeout(()=>f(me),0);return()=>{}},
  async createUserWithEmailAndPassword(e,p){if(e in users)throw{code:"auth/email-already-in-use"};users[e]=p;me=mkUser(e,a);return{user:me}},
  async signInWithEmailAndPassword(e,p){if(users[e]!==p)throw{code:"auth/invalid-credential"};me=mkUser(e,a);return{user:me}},
  async signOut(){me=null}};return a};
const mkUser=(e,a)=>({email:e,uid:"u-"+e,getIdToken:async()=>"tok",updatePassword:async p=>{users[e]=p},delete:async()=>{delete users[e];a.signOut()},reauthenticateWithCredential:async()=>{}});
const auths=[];
const fb={apps:[],
 initializeApp(c,n){const app={name:n||"[DEFAULT]",auth:()=>{if(!app._a){app._a=mkAuth();auths.push(app._a)}return app._a}};fb.apps.push(app);return app},
 firestore:()=>({collection:c=>query(c),settings(){}}),
 auth:()=>(fb.apps[0]||fb.initializeApp({})).auth()};
fb.auth.EmailAuthProvider={credential:(e,p)=>({e,p})};
fb.firestore.FieldValue={serverTimestamp:()=>Date.now(),delete:()=>null};
window.firebase=fb;window.__fb={store,users};
})();
