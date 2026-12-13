/* Seletor de vários bairros (estilo portais: chips + lista com caixinhas) */
(function(){
const css=`
.msel{position:relative;min-width:0}
.msel-box{display:flex;flex-wrap:wrap;align-items:center;gap:6px;min-height:46px;padding:6px 10px;border:1px solid var(--line,#e3e6ec);border-radius:10px;background:#fff;cursor:text}
.msel-box:focus-within{outline:3px solid var(--gold,#c79a5b);outline-offset:2px}
.msel-ic{flex:none;width:18px;height:18px;color:var(--mut,#5f6880)}
.msel-chip{display:inline-flex;align-items:center;gap:4px;background:var(--navy,#0f2b2d);color:#fff;border-radius:999px;padding:5px 6px 5px 12px;font-size:14px;font-weight:600;line-height:1.1}
.msel-chip button{border:0;background:rgba(255,255,255,.18);color:#fff;width:22px;height:22px;border-radius:50%;cursor:pointer;font-size:14px;line-height:1;padding:0}
.msel-in:focus-visible{outline:0!important}
.msel-in{flex:1 1 120px;min-width:90px;border:0!important;outline:0;padding:6px 2px!important;min-height:32px!important;font:inherit;font-size:16px;background:transparent;color:var(--ink,#1b2333)}
.msel-pn{position:absolute;left:0;right:0;top:calc(100% + 6px);background:#fff;border:1px solid var(--line,#e3e6ec);border-radius:12px;box-shadow:0 16px 40px rgba(15,43,45,.18);z-index:60;max-height:min(62vh,440px);display:flex;flex-direction:column;overflow:hidden;min-width:300px}
.msel-pn[hidden]{display:none}
.msel-ls{overflow:auto;padding:6px 0}
.msel-g{font-size:12px;font-weight:700;color:var(--mut,#5f6880);padding:10px 16px 4px;letter-spacing:.02em}
.msel-o{display:flex;align-items:center;gap:10px;width:100%;border:0;background:none;text-align:left;font:inherit;font-size:15px;padding:9px 16px;cursor:pointer;color:var(--ink,#1b2333)}
.msel-o:hover,.msel-o.hi{background:#f1f4f3}
.msel-o .ck{flex:none;width:20px;height:20px;border:2px solid #b7c0cc;border-radius:5px;display:grid;place-items:center;font-size:13px;color:#fff}
.msel-o[aria-checked="true"] .ck{background:var(--navy,#0f2b2d);border-color:var(--navy,#0f2b2d)}
.msel-o .n{margin-left:auto;font-size:13px;color:var(--mut,#5f6880)}
.msel-ft{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:10px 14px;border-top:1px solid var(--line,#e3e6ec);background:#fafbfc}
.msel-ft button{font:inherit;font-size:15px;font-weight:600;border-radius:999px;padding:9px 18px;cursor:pointer;min-height:40px}
.msel-cl{border:0;background:none;color:var(--navy,#0f2b2d);text-decoration:underline}
.msel-ok{border:0;background:var(--navy,#0f2b2d);color:#fff}
.msel-empty{padding:14px 16px;color:var(--mut,#5f6880);font-size:14px}
.msel.inl .msel-pn{position:static;box-shadow:none;border:1px solid var(--line,#e3e6ec);margin-top:8px;min-width:0;max-height:none}
.msel.inl .msel-ls{max-height:250px}
.msel.inl .msel-ok{display:none}
.msel.inl .msel-ft{padding:6px 12px}
@media(max-width:640px){.msel:not(.inl) .msel-pn{position:fixed;left:8px;right:8px;top:auto;bottom:8px;max-height:75vh;min-width:0}}
`;
const st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
const norm=s=>String(s||'').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'');
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
window.MSel=function(root,o){
 const sel=new Set();let opts=[];let hi=-1;
 root.classList.add('msel');if(o.inline)root.classList.add('inl');
 root.innerHTML=`<div class="msel-box"><svg class="msel-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg><span class="msel-chips"></span><input class="msel-in" type="text" autocomplete="off" role="combobox" aria-expanded="false" aria-label="${esc(o.label||'Bairros')}" placeholder="${esc(o.placeholder||'')}"></div><div class="msel-pn" hidden role="listbox" aria-multiselectable="true"><div class="msel-ls"></div><div class="msel-ft"><button type="button" class="msel-cl">Limpar</button><button type="button" class="msel-ok">Ver imóveis</button></div></div>`;
 const box=root.querySelector('.msel-box'),chips=root.querySelector('.msel-chips'),inp=root.querySelector('.msel-in'),pn=root.querySelector('.msel-pn'),ls=root.querySelector('.msel-ls');
 const fire=()=>{paintChips();o.onChange&&o.onChange(sel)};
 function paintChips(){chips.innerHTML=[...sel].map(v=>{const op=opts.find(x=>x.v===v);return `<span class="msel-chip">${esc(op?op.label:v)}<button type="button" data-rm="${esc(v)}" aria-label="Remover ${esc(op?op.label:v)}">✕</button></span>`}).join('');inp.placeholder=sel.size?(o.more||'+ bairro'):(o.placeholder||'')}
 function paintList(){const q=norm(inp.value.trim());const L=opts.filter(x=>!q||norm(x.label+' '+(x.group||'')).includes(q));
  if(!L.length){ls.innerHTML='<div class="msel-empty">Nenhum bairro encontrado.</div>';return}
  let g=null,h='';L.forEach((x,i)=>{if(x.group!==g){g=x.group;if(g)h+=`<div class="msel-g">${esc(g)}</div>`}h+=`<button type="button" class="msel-o${i===hi?' hi':''}" role="option" data-v="${esc(x.v)}" aria-checked="${sel.has(x.v)}"><span class="ck">${sel.has(x.v)?'✓':''}</span>${esc(x.label)}${x.n!=null?`<span class="n">${x.n}</span>`:''}</button>`});ls.innerHTML=h}
 const open=()=>{if(o.inline){paintList();return}if(!pn.hidden)return;pn.hidden=false;inp.setAttribute('aria-expanded','true');hi=-1;paintList()};
 const close=()=>{if(o.inline){inp.value='';paintList();return}pn.hidden=true;inp.setAttribute('aria-expanded','false');inp.value=''};
 box.addEventListener('click',e=>{const rm=e.target.closest('[data-rm]');if(rm){sel.delete(rm.dataset.rm);fire();if(!pn.hidden)paintList();return}inp.focus();open()});
 inp.addEventListener('focus',open);
 inp.addEventListener('input',()=>{open();hi=0;paintList()});
 inp.addEventListener('keydown',e=>{const bs=[...ls.querySelectorAll('.msel-o')];
  if(e.key==='ArrowDown'){e.preventDefault();hi=Math.min(hi+1,bs.length-1);paintList();ls.querySelector('.hi')?.scrollIntoView({block:'nearest'})}
  else if(e.key==='ArrowUp'){e.preventDefault();hi=Math.max(hi-1,0);paintList();ls.querySelector('.hi')?.scrollIntoView({block:'nearest'})}
  else if(e.key==='Enter'){e.preventDefault();const b=bs[hi>=0?hi:0];if(b){toggle(b.dataset.v);inp.value='';paintList()}}
  else if(e.key==='Escape'){close();inp.blur()}
  else if(e.key==='Backspace'&&!inp.value&&sel.size){sel.delete([...sel].pop());fire();paintList()}});
 function toggle(v){sel.has(v)?sel.delete(v):sel.add(v);fire()}
 ls.addEventListener('mousedown',e=>e.preventDefault());
 ls.addEventListener('click',e=>{const b=e.target.closest('.msel-o');if(!b)return;toggle(b.dataset.v);paintList()});
 root.querySelector('.msel-cl').onclick=()=>{sel.clear();fire();paintList()};
 root.querySelector('.msel-ok').onclick=()=>{close();o.onDone&&o.onDone()};
 document.addEventListener('mousedown',e=>{if(!root.contains(e.target))close()});
 return {opt:v=>opts.find(x=>x.v===v),get:()=>sel,set(a){sel.clear();(a||[]).forEach(v=>sel.add(v));fire()},clear(){sel.clear();fire()},
  refresh(list){opts=list;[...sel].forEach(v=>{if(!opts.some(x=>x.v===v))sel.delete(v)});paintChips();if(o.inline)pn.hidden=false;if(!pn.hidden)paintList()}};
};
})();
