/* Simulador padrão Fernando Farias · Hub Nogueira
   <div class="simx" data-cfg='{"tipo":"obra|fin|lote", ...}'></div> + <script src="/assets/sim.js"></script> */
(function(){
const css=`.simx .ctl{margin-bottom:20px}.simx label{display:block;font-weight:700;color:var(--mar,#0E3B36);margin-bottom:8px}
.simx .seg{display:inline-flex;flex-wrap:wrap;border:1px solid #d8cfbf;border-radius:40px;overflow:hidden}.simx .seg button{font:inherit;border:0;background:#fff;padding:10px 16px;cursor:pointer;color:#5E6965}.simx .seg button.on{background:var(--mar,#0E3B36);color:#fff}
.simx input[type=range]{width:100%;accent-color:var(--mar,#0E3B36);height:28px}.simx .esc{display:flex;justify-content:space-between;font-size:13px;color:#5E6965}
.simx input[type=number],.simx select{font:inherit;padding:8px 10px;border:1px solid #d8cfbf;border-radius:6px;background:#fff;max-width:100%}
.simx .res{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-top:6px}
.simx .res div{background:var(--areia,#F3EEE4);border-radius:6px;padding:14px}.simx .res span{display:block;font-size:13px;color:#5E6965}.simx .res b{display:block;font-family:Fraunces,Georgia,serif;font-size:24px;color:var(--mar,#0E3B36)}.simx .res i{font-style:normal;font-size:13px;font-weight:700;color:var(--ouro,#B8894A)}
.simx .nota{font-size:13px;color:#5E6965;margin-top:16px}.simx button:focus-visible,.simx input:focus-visible,.simx select:focus-visible{outline:3px solid var(--ouro,#B8894A);outline-offset:2px}`;
const st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
const T={pt:{un:'Unidades',u1:'unidade',uN:'unidades',sinal:'Entrada',tot:'Valor total',sp:n=>n>1?`Entrada (${n} parcelas de)`:'Entrada',m:n=>`${n} parcelas mensais de`,s:(n,l)=>`${n} ${l} de`,ch:p=>`Na entrega (${p}%)`,fx:'Cotação do dólar (referência)',pz:'Prazo',fin:'Valor financiado',sac:'1ª parcela (SAC)',price:'Parcela fixa (Price)',ent:'Entrada',lote:'Plano',parc:'Parcela mensal aprox.',imv:'Imóvel',sem:'semestrais',anos:a=>`${a} anos`},
 es:{un:'Unidades',u1:'unidad',uN:'unidades',sinal:'Seña',tot:'Valor total',sp:n=>n>1?`Seña (${n} pagos de)`:'Seña',m:n=>`${n} cuotas mensuales de`,s:(n,l)=>`${n} ${l} de`,ch:p=>`En la entrega (${p}%)`,fx:'Cotización del dólar (referencia)',pz:'Plazo',fin:'Valor financiado',sac:'1ª cuota (SAC)',price:'Cuota fija (Price)',ent:'Anticipo',lote:'Plan',parc:'Cuota mensual aprox.',imv:'Inmueble',sem:'semestrales',anos:a=>`${a} años`}};
const brl=v=>'R$ '+Math.round(v).toLocaleString('pt-BR');
document.querySelectorAll('.simx').forEach(box=>{
 const c=JSON.parse(box.dataset.cfg),L=T[c.lang||'pt'],usd=c.usd,id=Math.random().toString(36).slice(2,7);
 const fxv=()=>Math.max(1,+(box.querySelector('.fx')||{value:c.fx||5.7}).value||5.7);
 const du=v=>usd?'≈ USD '+(Math.round(v/fxv()/10)*10).toLocaleString(c.lang=='es'?'es-AR':'pt-BR'):'';
 const card=(lab,v)=>`<div><span>${lab}</span><b>${brl(v)}</b><i>${du(v)}</i></div>`;
 const seg=(cls,opts,on)=>`<div class="seg ${cls}" role="group">${opts.map((o,i)=>`<button type="button" data-v="${o[0]}" class="${i==on?'on':''}">${o[1]}</button>`).join('')}</div>`;
 let h='';
 if(c.tipo=='obra'){
  const maxU=c.maxU||1;
  if(maxU>1)h+=`<div class="ctl"><label>${L.un}</label>${seg('su',Array.from({length:maxU},(_,i)=>[i+1,`${i+1} ${i?L.uN:L.u1}`]),(c.u||1)-1)}</div>`;
  if(c.opcoes)h+=`<div class="ctl"><label for="o${id}">${L.imv}</label><select id="o${id}" class="op">${c.opcoes.map(o=>`<option value="${o.v}">${o.n} · ${brl(o.v)}</option>`).join('')}</select></div>`;
  h+=`<div class="ctl"><label for="s${id}">${L.sinal}: <b class="sp"></b> <i class="sv" style="font-style:normal;color:var(--ouro,#B8894A);font-weight:700"></i></label><input type="range" id="s${id}" class="sn" min="${c.sMin}" max="${c.sMax}" step="${c.sStep||1}" value="${c.sMin}"><div class="esc"><span>${c.sMin}%</span><span>${c.sMax}%</span></div></div>`;
 }
 if(c.tipo=='fin'){
  if(c.opcoes)h+=`<div class="ctl"><label for="o${id}">${L.imv}</label><select id="o${id}" class="op">${c.opcoes.map(o=>`<option value="${o.v}">${o.n} · ${brl(o.v)}</option>`).join('')}</select></div>`;
  h+=`<div class="ctl"><label for="s${id}">${L.ent}: <b class="sp"></b> <i class="sv" style="font-style:normal;color:var(--ouro,#B8894A);font-weight:700"></i></label><input type="range" id="s${id}" class="sn" min="${c.eMin||20}" max="80" step="5" value="${c.eMin||20}"><div class="esc"><span>${c.eMin||20}%</span><span>80%</span></div></div>`;
  h+=`<div class="ctl"><label>${L.pz}</label>${seg('pz',(c.prazos||[240,360,420]).map(p=>[p,L.anos(p/12)]),1)}</div>`;
 }
 if(c.tipo=='lote'){
  h+=`<div class="ctl"><label>${L.lote}</label>${seg('pl',c.planos.map(p=>[p.n,`${p.n}x`]),0)}</div>`;
 }
 if(usd)h+=`<div class="ctl"><label for="f${id}">${L.fx}</label><input type="number" id="f${id}" class="fx" value="${c.fx||5.7}" step="0.01" min="3" max="9" inputmode="decimal"></div>`;
 h+=`<div class="res"></div><p class="nota">${c.nota||''}</p>`;
 box.innerHTML=h;
 const q=s=>box.querySelector(s);let u=c.u||1;
 function calc(){let out='';
  if(c.tipo=='obra'){const P=(q('.op')?+q('.op').value:c.preco)*u,s=+q('.sn').value/100,ch=c.chaves/100,obra=Math.max(0,1-ch-s)*P;
   q('.sp').textContent=(Math.round(s*1000)/10).toLocaleString('pt-BR')+'%';q('.sv').textContent='· '+brl(s*P);
   out=card(L.tot,P)+card(L.sp(c.nP||1),s*P/(c.nP||1))+card(L.m(c.nM),obra*c.rM/c.nM)+(c.nS?card(L.s(c.nS,c.lS||L.sem),obra*(1-c.rM)/c.nS):'')+card(L.ch(c.chaves),ch*P);}
  if(c.tipo=='fin'){const P=q('.op')?+q('.op').value:c.preco,e=+q('.sn').value/100,n=+q('.pz .on').dataset.v,F=P*(1-e),i=Math.pow(1+c.taxa/100,1/12)-1;
   q('.sp').textContent=Math.round(e*100)+'%';q('.sv').textContent='· '+brl(e*P);
   out=card(L.tot,P)+card(L.ent,e*P)+card(L.fin,F)+card(L.sac,F/n+F*i)+card(L.price,F*i/(1-Math.pow(1+i,-n)));}
  if(c.tipo=='lote'){const p=c.planos.find(x=>x.n==+q('.pl .on').dataset.v),E=p.v*c.ent/100;
   out=card(L.tot,p.v)+card(L.ent+` (~${c.ent}%)`,E)+card(L.parc,(p.v-E)/p.n);}
  q('.res').innerHTML=out;}
 box.querySelectorAll('.seg').forEach(g=>g.querySelectorAll('button').forEach(b=>b.onclick=()=>{g.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));if(g.classList.contains('su'))u=+b.dataset.v;calc()}));
 box.querySelectorAll('input,select').forEach(x=>x.addEventListener('input',calc));calc();
});})();
