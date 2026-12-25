// Worlds, people and textures live in data/*.js so the game opens by double-click, with no server.
const wait={};const done={};window.__DATA=(k,b)=>{done[k]=b;wait[k]?.()};window.__TEX=t=>{done.tex=t;wait.tex?.()};
const script=(k)=>new Promise((ok,no)=>{if(done[k])return ok();wait[k]=ok;const s=document.createElement('script');s.src=`data/${k}.js`;s.onerror=()=>no(Error('Missing file data/'+k+'.js'));document.head.append(s)});
export async function pack(k){await script(k);const s=atob(done[k]);delete done[k];const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);
 const buf=await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();const n=new DataView(buf).getUint32(0,true),head=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,n)));return{head,buf,off:4+n}}
export async function images(){await script('tex');const o={};await Promise.all(Object.entries(done.tex).map(async([k,b])=>{const i=new Image();await new Promise((ok,no)=>{i.onload=ok;i.onerror=()=>no(Error('Bad texture '+k));i.src='data:image/jpeg;base64,'+b});o[k]=i}));delete done.tex;return o}
