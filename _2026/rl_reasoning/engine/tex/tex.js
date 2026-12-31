// stdin: JSON list of TeX strings -> stdout: JSON list of glyph lists. \class{name}{...} tags survive as part names.
const {mathjax}=require('mathjax-full/js/mathjax.js');const {TeX}=require('mathjax-full/js/input/tex.js');
const {SVG}=require('mathjax-full/js/output/svg.js');const {liteAdaptor}=require('mathjax-full/js/adaptors/liteAdaptor.js');
const {RegisterHTMLHandler}=require('mathjax-full/js/handlers/html.js');const {AllPackages}=require('mathjax-full/js/input/tex/AllPackages.js');
const a=liteAdaptor();RegisterHTMLHandler(a);
const doc=mathjax.document('',{InputJax:new TeX({packages:AllPackages}),OutputJax:new SVG({fontCache:'none'})});
const mul=(m,n)=>[m[0]*n[0]+m[2]*n[1],m[1]*n[0]+m[3]*n[1],m[0]*n[2]+m[2]*n[3],m[1]*n[2]+m[3]*n[3],m[0]*n[4]+m[2]*n[5]+m[4],m[1]*n[4]+m[3]*n[5]+m[5]];
function tr(s){let m=[1,0,0,1,0,0];if(!s)return m;for(const g of s.matchAll(/(\w+)\(([^)]*)\)/g)){const v=g[2].split(/[ ,]+/).map(Number);
 if(g[1]=='translate')m=mul(m,[1,0,0,1,v[0],v[1]||0]);else if(g[1]=='scale')m=mul(m,[v[0],0,0,v.length>1?v[1]:v[0],0,0]);else if(g[1]=='matrix')m=mul(m,v);}return m;}
function walk(n,m,part,out){if(!n.kind||n.kind=='#text')return;const at=k=>a.getAttribute(n,k);m=mul(m,tr(at('transform')));
 const c=at('class');if(c&&!c.trim().startsWith('MathJax')&&c.trim())part=c.trim();
 if(n.kind=='path'&&at('d'))out.push({d:at('d'),m,part});
 else if(n.kind=='rect'){const x=+at('x')||0,y=+at('y')||0,w=+at('width'),h=+at('height');if(w>0&&h>0)out.push({d:`M${x} ${y}h${w}v${h}h${-w}Z`,m,part});}
 else if(n.kind=='svg'&&at('viewBox')&&out.root){const vb=at('viewBox').split(' ').map(Number);const W=+at('width'),H=+at('height');m=mul(m,[1,0,0,1,(+at('x')||0),(+at('y')||0)]);m=mul(m,[W/vb[2],0,0,H/vb[3],0,0]);m=mul(m,[1,0,0,1,-vb[0],-vb[1]]);}
 for(const k of a.childNodes(n))walk(k,m,part,out);}
let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{process.stdout.write(JSON.stringify(JSON.parse(s).map(t=>{const n=doc.convert(t,{display:true});const svg=a.firstChild(n);const out=[];out.root=false;for(const k of a.childNodes(svg)){walk(k,[1,0,0,1,0,0],'',out);}return out.map(g=>g);})));});
