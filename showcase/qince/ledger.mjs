import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {Workbook,SpreadsheetFile,FileBlob} from '@oai/artifact-tool';
import assert from 'node:assert/strict';
process.chdir(path.dirname(fileURLToPath(import.meta.url)));
const folder='artifacts';
const output=folder+'/高价值政策整理台账.xlsx';
const records=JSON.parse(await fs.readFile('records.json','utf8'));
const wb=Workbook.create({defaultFont:'Helvetica Neue'});
const tracker=wb.worksheets.add('政策台账'),details=wb.worksheets.add('条件与材料'),guide=wb.worksheets.add('整理方法');
const dt=s=>s?new Date(s+'T00:00:00Z'):null;
const font='Helvetica Neue',blue='#104DAD',ink='#152E52',gray='#405979';
const titleFont={name:font,bold:true,color:ink,size:10};
const prompts={
 'XA-001':['提前准备','股东能否接受转股？核心技术归谁所有？'],
 'CN-002':['优先核对','哪些支出属于研发，哪些只是常规产品更新？'],
 'XA-003':['历史归档','合同、发票和实付各是多少？项目得到过财政支持吗？'],
 'CN-004':['提前准备','核心知识产权对应哪款产品？高新收入占比是多少？'],
 'SN-005':['提前准备','检测合同签了吗？这家机构能接当期创新券吗？'],
 'CN-006':['优先核对','四季平均用工含派遣人员吗？所得额是否在限额内？']
};
function table(sheet,headers,rows,widths,tableName){
 const cols=headers.length, height=rows.length+1;
 const r=sheet.getRangeByIndexes(0,0,height,cols);
 r.values=[headers,...rows];r.format.font={name:font,size:10,color:ink};
 r.format.verticalAlignment='center';r.format.wrapText=true;r.format.rowHeight=100;
 const t=sheet.tables.add(r.address.split('!').pop(),true,tableName);
 t.style='TableStyleLight1';t.showFilterButton=true;t.showBandedRows=false;
 const head=sheet.getRangeByIndexes(0,0,1,cols);
 head.format.fill='#E6F0FF';head.format.font=titleFont;head.format.horizontalAlignment='center';head.format.rowHeight=33;
 widths.forEach((n,i)=>{sheet.getCell(0,i).format.columnWidthPx=n});
 sheet.freezePanes.freezeRows(1);sheet.freezePanes.freezeColumns(2);
 sheet.showGridLines=true;
}
table(tracker,['事项编号','政策事项（AI 初稿）','处理建议','建议首问（非访谈记录）','办理口径','人工复核','整理人','复核人','企业提交节点','部门推荐节点','补正节点','下次回看','整理日','建议动作','依据位置','原文链接','补充依据','依据类型','证据范围与待核事项'],
 records.map(p=>[p.id,p.name,...prompts[p.id],p.mode,'待复核',null,null,dt(p.end),dt(p.rec),dt(p.fix),null,dt('2026-12-31'),p.action,p.agency+'\n'+p.basis,null,null,p.evidence,p.scope]),
 [110,209,116,270,134,110,100,100,136,136,136,136,136,325,295,187,190,139,342],'PolicyTracker');
table(details,['事项编号','政策事项','层级','主题','适用对象','支持方式及计算口径','限制与排除项','申报及办理时间','建议先备材料'],
 records.map(p=>[p.id,p.name,p.area,p.cat,p.who,p.rule,p.exclude,p.time,p.papers.join('\n')]),
 [110,209,103,110,335,355,340,327,280],'Eligibility');
const list=(s,addr,values)=>s.getRange(addr).dataValidation={rule:{type:'list',values}};
list(tracker,'C2:C101',['优先核对','提前准备','历史归档','暂不收录']);
list(tracker,'E2:E101',['跟踪批次','按税期办理','按批次认定','往期案例','当期受理','待核窗口']);
list(tracker,'F2:F101',['待复核','需补材料','复核通过','已撤回']);
list(details,'C2:C101',['国家级','陕西省','西安市','区县或开发区']);
list(details,'D2:D101',['科技金融','税收优惠','产业扶持','资质认定','人才政策','其他']);
tracker.getRange('I2:M101').setNumberFormat('yyyy-mm-dd');
tracker.getRange('I2:M101').format.horizontalAlignment='right';
tracker.getRange('A2:A7').format.font={name:font,color:blue,size:10,bold:true};
details.getRange('A2:A7').format.font={name:font,color:blue,size:10,bold:true};
for(const [i,p] of records.entries()){
 const add=(c,url,name)=>{
  const cell=tracker.getRange(c+(i+2));
  cell.formulas=[[`=HYPERLINK("${url}","${name}")`]];
  cell.format.font={name:font,color:blue,size:10,underline:'single'};
 };
 add('P',p.url,p.name);if(p.more)add('Q',p.more,p.extra);
}
function flag(addr,condition,fill,color){
 tracker.getRange(addr).conditionalFormats.addCustom(condition,{fill,font:{color,bold:true}});
}
flag('F2:F101','=AND($B2<>"",$F2="待复核")','#FFF1CE','#885100');
flag('F2:F101','=AND($B2<>"",$F2="复核通过",OR($G2="",$H2="",$G2=$H2,$P2=""))','#FCE3DF','#A13022');
flag('L2:L101','=AND($B2<>"",$C2<>"历史归档",$F2<>"已撤回",$L2>0,$L2<TODAY())','#FCE3DF','#A13022');
flag('L2:L101','=AND($B2<>"",$C2<>"历史归档",$F2<>"已撤回",$L2>=TODAY(),$L2<TODAY()+8)','#FFEEB7','#885100');
flag('C2:C101','=AND($B2<>"",$C2="历史归档")','#EFF3F8','#526680');
guide.showGridLines=false;
guide.getRange('A1:A23').format.columnWidth=2;
for(const [i,width] of [180,420,433].entries())guide.getCell(0,i+1).format.columnWidthPx=width;
guide.getRange('B2:D20').format.font={name:font,size:10,color:ink};
guide.getRange('B2:D20').format.verticalAlignment='center';
guide.getRange('B2').values=[['西安企业政策筛选与复核']];
guide.getRange('B2').format.font={...titleFont,size:14};
guide.getRange('B2:D2').format.rowHeight=29;
guide.getRange('B2:D2').format.borders={bottom:{style:'thin',color:'#BCD4F2'}};
guide.getRange('B3:D3').values=[['AI 整理 · 待人工复核','六项政策摘要据公开资料整理，非政府发布的台账。','优先级、首问和备料为建议；示例非真实企业申报或到账记录。']];
guide.getRange('B3:D3').format.wrapText=true;
guide.getRange('B3:D3').format.rowHeight=36;
guide.getRange('B3').format.font={name:font,size:10,color:gray};
guide.getRange('B4').format.rowHeight=7;
const method=[
 ['筛选顺序','要做的事','怎样判断做完了'],
 ['1. 先选客户','第一轮选西安有研发、设备改造或检验检测需求的制造业中小企业。先找一项能改变企业决定的条件。','能说出企业现在要做什么、能得到什么、先问什么。没有客户场景的文件先留在线索池。'],
 ['2. 从日报挑线索','每天查看陕西政策监测日报。按事项、地区和批次合并转载。先找主管部门原文，再核申报指南、附件、修订和区县通知。','在政策台账新增唯一编号和来源。不同批次单独编号，修改通知要与原通知关联。缺少依据时标为待复核。'],
 ['3. 排处理顺序','优先核对：有目标企业、可解释的收益和明确办理路径。提前准备：有价值但未见当期窗口，或需要提前备证。','历史归档：已截止的批次只作案例。暂不收录：重复转载、无明确企业动作的新闻。金额上限不决定优先级。'],
 ['4. 拆成条件','在条件与材料表用同一编号填写对象、计算规则、排除项、时间和凭证。逐条写明主体、门槛、年度口径及证明材料。','同一事项有多个支持方向时分行。政策有效期、企业截止、部门推荐、补正分别记录。空白日期不代表常年受理。'],
 ['5. 用企业反推','每条至少准备一个符合例子、一个排除例子和一个缺资料例子。用另一组金额核算封顶值。','输出：值得核对、发现限制或证据不足，并说明原因。补贴、投资、税前扣除不能相加作为预计到账额。'],
 ['6. 二人复核','整理人写明来源章节和附件版本，另一人核对象、日期、公式和负面条件。两人分别署名。未通过前只作内部样例。','复核通过但缺原文、缺姓名或两人同名时检查复核栏。标当期受理还需当期通知及属地入口，不能只看文件有效期。'],
 ['7. 安排回看','跟踪中的事项填写下次回看日。开放申报的每天核变更，储备项目每周回看。到期归档，修订后重新复核。','在下次回看栏筛选临期和逾期事项。新增一条时在连续表格末行录入，同一编号同步到条件与材料。前 100 条有下拉项。'],
 ['历史批次与虚构算例','2026 年第四批：企业须在 9 月 25 日前提交。9 月 28 日为部门推荐节点，10 月 8 日为补正节点。','虚构：合同、发票不含税额和实付分别为 120 万、100 万和 80 万元，按 50% 上限测算。二级最多 30 万，三级最多 40 万。'],
 ['首批工作建议','建议先从日报选 10 条线索，完成 3 张有依据的政策卡，访谈 3 家企业。按客户反问修正后再扩充到 30 条、100 条。','每张卡能回答：适合谁、能获何种支持、何时办、缺什么、下一步找谁。历史批次不计入当前可申报事项。']
];
guide.getRange('B5:D14').values=method;guide.getRange('B5:D14').format.wrapText=true;
guide.getRange('B5:D14').format.rowHeight=61;
guide.getRange('B5:D5').format.fill='#E6F0FF';guide.getRange('B5:D5').format.rowHeight=24;
guide.getRange('B5:D5').format.horizontalAlignment='center';
guide.getRange('B5:D5').format.font=titleFont;
guide.getRange('B6:B14').format.font={...titleFont,color:blue};
for(const r of [7,9,11,13])guide.getRange(`B${r}:D${r}`).format.fill='#F5F9FE';
wb.recalculate();
const summary=await wb.inspect({kind:'table',range:'政策台账!A2:F3',include:'values,formulas',tableMaxCols:6,tableMaxRows:2,maxChars:340});
console.log(summary.ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:3},maxChars:300})).ndjson);
await fs.mkdir(folder,{recursive:true});
await (await SpreadsheetFile.exportXlsx(wb)).save(output);
const back=await SpreadsheetFile.importXlsx(await FileBlob.load(output));
for(const [i,range] of ['A1:G7','A1:F7','A1:D14','I1:S7','G1:I7'].entries()){
 const s=back.worksheets.getItemAt([0,1,2,0,1][i]);
 console.log(s.name,s.getRange('B2').values[0][0]);
 const v=await wb.render({sheetName:s.name,range,scale:1,format:'png'});
 await fs.writeFile(`check-${i}.png`,new Uint8Array(await v.arrayBuffer()));
}
const saved=back.worksheets.getItemAt(0);
for(const [i,p] of records.entries()){
 assert.equal(saved.getCell(i+1,0).values[0][0],p.id);
 assert.equal(saved.getCell(i+1,5).values[0][0],'待复核');
 assert.equal(saved.getCell(i+1,18).values[0][0],p.scope);
 assert.ok(saved.getCell(i+1,15).formulas[0][0].includes(p.url));
 if(p.more)assert.ok(saved.getCell(i+1,16).formulas[0][0].includes(p.more));
}
console.log('Verified',saved.getRange('P2').values,saved.getRange('I4:K4').values);
