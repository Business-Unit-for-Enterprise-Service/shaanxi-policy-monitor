const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const icons={
  pin:`<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.75"/>`,
  save:`<path d="M6 3h12a1 1 0 0 1 1 1v17l-7-4-7 4V4a1 1 0 0 1 1-1Z"/>`,
  spark:`<path d="M10 3c1.5 7 2.5 8 9 9-6.5 1.5-7.5 2.5-9 10-1.4-7-2-8.5-8-10 6-1 7-2 8-9Z" fill="currentColor"/><path d="M18.5 2v6M15.5 5h6M19 16v4m-2-2h4"/>`,
  grid:`<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>`,
  rows:`<path d="M8 5h13M8 12h13M8 19h13M3 5h.5M3 12h.5M3 19h.5"/>`,
  x:`<path d="m6 6 12 12M18 6 6 18"/>`,down:`<path d="m6 9 6 6 6-6"/>`,
  shield:`<path d="M12 2 3.5 6v6c0 6 8.5 10 8.5 10s8.5-4 8.5-10V6Z"/><path d="m8.5 12 2.5 2.5 5-5"/>`,
  search:`<circle cx="10.6" cy="10.6" r="7.6"/><path d="M16 16l5 5"/>`,
  right:`<path d="M4 12h16m-6-6 6 6-6 6"/>`,link:`<path d="M8 16 20 4m-9 0h9v9M6 6H3v15h15v-3"/>`,
};
const icon=name=>`<svg aria-hidden="true" width="19" height="19" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round">${icons[name]}</svg>`;
$$('[data-icon]').forEach(e=>e.innerHTML=icon(e.dataset.icon));
const savedKey='qince:xian:star:1', panel=$('#panel'),content=$('#content'),cards=$('#cards'),q=$('#q'),area=$('#area');
let saved=new Set(),category='',onlySaved=false,term='',toastId,profile={};
try{saved=new Set(JSON.parse(localStorage.getItem(savedKey)||'[]').filter(id=>data.some(p=>p.id===id)))}catch{}
const getRecord=id=>data.find(p=>p.id===id);
const cats=['','科技金融','税收优惠','产业扶持','资质认定'];
const statusTag=p=>`<span class="status ${p.end?'old':p.mode==='按税期办理'?'tax':''}">${p.mode}</span>`;
const colors={fund:['#1d61e7','#e6efff'],science:['#008a83','#ddf7f4'],factory:['#7152dc','#f0eaff'],award:['#dc7a24','#fff0df'],ticket:['#2e77e5','#e3f2ff'],bill:['#008578','#e0f6ed']};
Object.assign(icons,{
  fund:`<path d="m3 9 9-6 9 6v1H3Z" fill="currentColor" fill-opacity=".22"/><path d="M5 13v5m5-5v5m4-5v5m5-5v5M3 21h18"/>`,
  science:`<path d="M9 3h6m-5 0v6L3.7 19a1.5 1.5 0 0 0 1.3 2h14a1.5 1.5 0 0 0 1.3-2L14 9V3"/><path d="M7 14c5-2 7 2.5 10 0l3 6H4Z" fill="currentColor" fill-opacity=".22"/><circle cx="18" cy="7" r=".8"/>`,
  factory:`<path d="M3 21V9l7 4V9l6 4V4h4l1 17Z" fill="currentColor" fill-opacity=".14"/><path d="M7 17h1m3 0h1m3 0h1M3 4a4 4 0 0 1 6 2M5 7h.5"/>`,
  award:`<circle cx="12" cy="9" r="6.5" fill="currentColor" fill-opacity=".18"/><path d="m8 14-2 8 6-3 6 3-2-8M9 9l2 2 4-4"/>`,
  ticket:`<path d="M2 5h20v5a2 2 0 0 0 0 4v5H2v-5a2 2 0 0 0 0-4Z" fill="currentColor" fill-opacity=".15"/><path d="M15 8v1m0 3v1m0 3v.5M7 12h4"/>`,
  bill:`<path d="M5 3h14v18l-3-2-4 2-4-2-3 2Z" fill="currentColor" fill-opacity=".14"/><path d="M9 7l3 3 3-3m-6 4h6m-3 0v5m-3-2h6"/>`
});
function card(p){
 const [color,bg]=colors[p.icon],star=saved.has(p.id);
 return `<article class="card" style="--color:${color};--bg:${bg}">
 <div class="row tagline"><div class="pic">${icon(p.icon)}</div>${p.cat}<small>${p.area}</small>
 <button class="bookmark ${star?'on':''}" aria-pressed="${star}" data-star="${p.id}" aria-label="${star?'取消收藏':'收藏'}${p.name}">${icon('save')}</button></div>
 <h3><button class="open" data-id="${p.id}">${p.name}</button></h3><p>${p.desc}</p>
 <div class="row sum"><div class="value"><span>${p.label}</span><b class="${p.unit?'':'chinese'}">${p.value}</b>${p.unit}</div>${statusTag(p)}</div></article>`;
}
function render(){
 $('#badge').hidden=!saved.size;
 $('#lib-title').textContent=onlySaved?'我的收藏':term?'搜索结果':'精选政策';
 $('#tabs').innerHTML=cats.map(c=>`<button data-cat="${c}" class="${c===category?'chosen':''}" aria-pressed="${c===category}">${c||'全部政策'}</button>`).join('');
 const matches=data.filter(p=>(!onlySaved||saved.has(p.id))&&(!category||p.cat===category)&&(!area.value||p.area===area.value)
  &&term.toLowerCase().split(/\s+/).every(t=>[p.name,p.cat,p.tags,p.area,p.desc,p.who,p.agency,p.rule,p.action].join(' ').toLowerCase().includes(t)));
 const fb=$('#feedback');fb.replaceChildren();
 if(onlySaved||term||category||area.value){
  const s=document.createElement('span');s.textContent=(term?'“'+term+'” · ':'')+`共 ${matches.length} 项`;
  const b=document.createElement('button');b.textContent='查看全部政策';b.dataset.reset='';fb.append(s,b);
 }
 cards.innerHTML=matches.map(card).join('')||`<div class="blank"><h3>${onlySaved&&!saved.size?'还没有收藏的政策':'没有找到相符的政策'}</h3><p>${onlySaved&&!saved.size?'点击政策卡片右上角的书签，即可在本机保存。':'可以试试“研发”或“数字化改造”，也可以重新选择政策层级。'}</p><button class="primary" data-reset>浏览政策库</button></div>`;
}
function go(search='',savedView=false,scroll=true){
 term=search.trim();category='';area.value='';q.value=term;onlySaved=savedView;render();
 if(scroll) $('#policies').scrollIntoView();
}
$('#find').onsubmit=e=>{e.preventDefault();go(q.value)};
q.onsearch=()=>{if(!q.value&&term)go('')};
$$('.quick button').forEach(el=>el.onclick=()=>go(el.textContent));
area.onchange=render;
for(const el of $$('.views button'))el.onclick=()=>{
 cards.classList.toggle('linear',el.id==='list');
 for(const b of $$('.views button')){b.classList.toggle('chosen',b===el);b.setAttribute('aria-pressed',b===el)}
};
function mark(id){
 saved.has(id)?saved.delete(id):saved.add(id);
 let msg=saved.has(id)?'已添加到我的收藏':'已取消收藏';
 try{localStorage.setItem(savedKey,JSON.stringify([...saved]))}catch{msg+='（仅本次打开有效）'}
 render();
 if(panel.open){const b=$('#content [data-star]');if(b)b.innerHTML=icon('save')+(saved.has(id)?'取消收藏':'收藏政策');return}
 $('#toast').textContent=msg;$('#toast').className='show';clearTimeout(toastId);toastId=setTimeout(()=>$('#toast').className='',1800)
}
function show(type,title,html){
 $('#panelType').textContent=type;
 content.innerHTML=`<h2 id="caption">${title}</h2>`+html;
 if(!panel.open)panel.showModal();panel.scrollTop=0;
 $('#close').focus({preventScroll:true});
}
$('#close').onclick=()=>panel.close();
panel.onclick=e=>{if(e.target===panel){const r=panel.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)panel.close()}};
const link=(url,title)=>`<a target="_blank" rel="noopener noreferrer" href="${url}">${title} ${icon('link')}</a>`;
function details(p,back=false){
 show(`政策解读　/　${p.area}　/　${p.cat}`,p.name,`
 ${statusTag(p)}
 <div class="box"><h3>支持方式</h3><p>${p.rule}</p>
 ${p.end?'<div class="actions"><button class="primary" data-calc>测算往期补助上限 '+icon('right')+'</button></div>':''}</div>
 <h3>哪些企业值得关注</h3><p>${p.who}</p>
 <h3>还需要核对什么</h3><p>${p.exclude}</p>
 <h3>办理时间</h3><p>${p.time}</p>
 <h3>建议先备齐</h3><ul>${p.papers.map(t=>`<li>${t}</li>`).join('')}</ul>
 <div class="box"><h3>下一步</h3><p>${p.action}</p></div>
 <h3>${p.evidence} · 人工待复核</h3><p>${p.scope}</p>
 <p class="hint">${p.agency} · ${p.basis}。备料清单和下一步为整理建议。</p>
 <div class="links">${link(p.url,'官方依据')}${p.more?link(p.more,p.extra):''}</div>
 <div class="actions">${back?'<button class="primary" data-back>返回匹配结果</button>':'<button class="primary" data-match>试试企业匹配</button>'}
 <button class="secondary" data-star="${p.id}">${icon('save')}${saved.has(p.id)?'取消收藏':'收藏政策'}</button></div>`);
}
function calc(){
 const p=getRecord('XA-003');
 show('补贴测算　/　2026 年第四批已截止','数字化改造补助测算',`
 <p><strong>虚构算例</strong> · 合同、发票、实付金额和评测等级均为演示假设。可替换为自己的数据，试算往期理论上限。</p>
 <div class="fields" style="margin-top:16px">
 <label>合同金额（万元）<input type="number" min="0" step=".01" value="120" id="contract"></label>
 <label>不含税发票额（万元）<input type="number" min="0" step=".01" value="100" id="invoice"></label>
 <label>付款金额（万元）<input type="number" min="0" step=".01" value="80" id="payment"></label>
 <label>改造后评测等级<select id="level"><option value="">尚未评测</option><option value="0">未达二级</option><option value="30">二级</option><option value="50" selected>三级</option><option value="100">四级</option></select></label>
 </div>
 <div class="box" aria-live="polite" id="estimate"></div>
 <p class="hint">已假设主体、项目日期、支出范围及不重复支持等条件成立。实际补助另受评测、审核及财政预算影响。该批于 2026 年 9 月截止。</p>
 <div class="actions"><button class="primary" data-id="${p.id}">查看完整条件</button>${link(p.url,'市工信局原文')}</div>`);
 for(const el of $$('.fields input,.fields select')) el.oninput=calculate;
 calculate()
}
function calculate(){
 const cash=$$('.fields input').map(e=>e.valueAsNumber),out=$('#estimate'),cap=$('#level').value;
 if(cash.some(v=>!Number.isFinite(v)||v<0||v>1e9)){out.textContent='请完整填写三项非负金额，单位为万元。';return}
 if(!cap){out.textContent='评测等级待确认，暂不能确定补助上限。';return}
 if(cap==='0'){out.textContent='本批要求改造后至少达到二级，当前等级未达到门槛。';return}
 const base=Math.min(...cash),result=Math.min(base*.5,+cap);
 const num=v=>v.toLocaleString('zh-CN',{maximumFractionDigits:4});
 out.innerHTML=`<p>模拟上限　<big>${num(result)} 万元</big></p>
 <p>三项取低值 ${num(base)} 万元 × 50% = ${num(base*.5)} 万元。${$('#level').selectedOptions[0].textContent}封顶 ${cap} 万元，${base*.5>+cap?'取等级上限。':'按投入比例测算。'}</p>`;
}
const groups=[
 ['企业注册地',['西安市','陕西省内其他地区','陕西省外']],
 ['主营业务',['制造业','科技与软件服务','批发零售','其他行业']],
 ['最想解决的问题',['改造产线','研发减税','融资转化','资质认定','采购检测','小微减税']]
];
const recommendation=[
 ['XA-003','对照往期条件，核实项目实施地、制造业中小企业划型及评测等级。'],
 ['CN-002','核对查账征收和研发活动范围，再按项目归集费用。'],
 ['XA-001','确认成果权属、所在地和转股意愿，等待当期征集要求。'],
 ['CN-004','按核心技术领域、知识产权和研发费用占比初筛。'],
 ['SN-005','购入服务前，先核对接券机构和当期目录。'],
 ['CN-006','先计算应纳税所得额，再核实人数和资产的季度平均值。']
];
function match(){
 show('智能匹配　/　企业需求初筛','了解你的企业',`
 <p>选择三项信息，查看适合优先核对的政策。</p>
 ${groups.map(([t,opts],k)=>`<h3>${k+1}. ${t}</h3><div class="picks" role="group" aria-label="${t}">${opts.map((text,n)=>`<button aria-pressed="${profile[k]===n}" data-group="${k}" data-n="${n}">${text}</button>`).join('')}</div>`).join('')}
 <p class="hint">仅在本页按所选条件筛选 ${data.length} 项政策，不提交企业资料。制造业示例为虚构场景。</p>
 <p id="need" role="status"></p>
 <div class="actions"><button class="primary" data-result>查看匹配结果 ${icon('right')}</button><button class="secondary" data-sample>体验制造业示例</button></div>`);
}
function results(){
 const [reg,biz,goal]=groups.map((_,i)=>profile[i]);
 if([reg,biz,goal].includes(undefined)){$('#need').textContent='请补选：'+groups.filter((_,i)=>profile[i]===undefined).map(x=>x[0]).join('、');return}
 const [id,why]=recommendation[goal],main=getRecord(id);
 const reason=p=>{
  if(p.area==='西安市'&&reg!==0)return '按当前注册地，不直接推荐西安市本地支持。';
  if(p.area==='陕西省'&&reg===2)return '请先向主管部门核实省外主体能否享受陕西省支持。';
  if(p.id==='XA-003'&&biz!==0)return '本批对象限定为制造业中小企业，所选行业与该批要求不符。';
  if(p.id==='CN-002'&&biz===2)return '批发零售属于负面清单行业，应先按年度主营业务收入占比核定行业。';
  return '';
 };
 const other=({0:[4,1],1:[3,5],2:[3,4],3:[1,5],4:[1,5],5:[1,3]})[goal];
 const plan=other.map(k=>recommendation[k]).filter(([i])=>!reason(getRecord(i)));
 const hit=(p,label,r)=>`<div class="hit"><strong>${label}</strong>
 <button data-id="${p.id}" data-from="matches">${p.name}${icon('right')}</button>
 <p>${r}</p><p class="hint">${p.area} · ${p.mode}</p></div>`;
 show('智能匹配　/　结果','企业政策初筛',`
 <p>${groups.map((g,i)=>g[1][profile[i]]).join('　/　')}</p>
 <div class="box"><p>${reason(main)?'首选方向存在限制，请先核对原因。':main.end?'该批已结束，可以参考材料和测算方式，为后续通知做准备。':'建议先看“'+main.name+'”。是否适用还需要结合下列材料核实。'}</p></div>
 ${hit(main,reason(main)?'需要确认的限制':main.end?'往期参考':'优先核对',reason(main)||why)}
 ${plan.map(([i,t])=>hit(getRecord(i),'还可了解',t)).join('')}
 <p class="hint">初筛只反映方向相关性，不代表资格通过或正在受理。</p>
 <div class="actions"><button class="secondary" data-match>修改选择</button>${id==='XA-003'&&!reason(main)?'<button class="primary" data-calc>试算往期补助</button>':''}</div>`);
}
function about(){
 show('关于秦策','给西安企业的政策顾问',`<p>一项政策到底和企业有什么关系？秦策从适用对象、支持方式、限制条件和办理时间四方面整理公开文件，帮助企业决定下一步该做什么。</p>
 <div class="box"><h3>当前体验版</h3><p>已整理 ${data.length} 个政策事项，提供分类搜索、条件初筛、往期补助测算和本机收藏。资料整理于 2026 年 12 月 31 日。</p></div>
 <h3>怎么判断能不能申报</h3><p>先看政策范围，再查主管部门当期通知和区县要求。往期案例可用来演练，不代表新批次沿用原标准。</p>
 <h3>资料来源</h3><p>政策摘要由 AI 根据公开资料整理，尚待人工复核。匹配为本地规则筛选，建议清单由整理者拟定。示例企业和金额均为虚构。请联网查看所附原文，本页不受理申报。</p><div class="actions"><button class="primary" data-match>体验智能匹配</button><button class="secondary" data-calc>试算数字化补助</button></div>`);
}
document.addEventListener('click',e=>{
 const b=e.target.closest('button,a');if(!b)return;
 const d=b.dataset;
 if('home'in d)go('',false,false);
 else if('saved'in d)go('',true);
 else if('reset'in d)go();
 else if('cat'in d){category=d.cat;render()}
 else if('star'in d)mark(d.star);
 else if('calc'in d)calc();
 else if('id'in d)details(getRecord(d.id),d.from==='matches');
 else if('match'in d)match();
 else if('about'in d)about();
 else if('group'in d){
  profile[d.group]=Number(d.n);
  for(const el of b.parentElement.children)el.setAttribute('aria-pressed',b===el);
  $('#need').textContent='';
 }
 else if('sample'in d){profile={0:0,1:0,2:0};results()}
 else if('result'in d||'back'in d)results();
});
function nav(){
 const below=$('#policies').getBoundingClientRect().top<=90||scrollY+innerHeight>=document.documentElement.scrollHeight-2&&scrollY>0;
 $$('nav a').forEach((a,i)=>a.classList.toggle('active',below===(i===1)));
}
window.addEventListener('scroll',nav,{passive:true});
render();
