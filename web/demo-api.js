// Browser-only synthetic API. No external requests, secrets, or server-side identity.
let signedIn=false;
const productSeed=[['P-101','Pressure sensor',48,20,4100],['P-102','Control relay',9,18,1850],['P-103','Temperature probe',72,25,2400],['P-104','Flow meter',12,20,8900],['P-105','Valve assembly',35,12,5700],['P-106','Calibration kit',5,8,12500]];
let products=productSeed.map(([sku,name,stock,minimum,price])=>({sku,name,stock,minimum,price}));
const now=()=>new Date().toISOString();
const sales=Object.fromEntries(products.map((p,j)=>[p.sku,Array.from({length:84},(_,i)=>({day:new Date(Date.UTC(2026,0,1+i)).toISOString().slice(0,10),units:Math.max(0,Math.round(4+j*.8+i*.035+(i%7<5?3:-2)+1.5*Math.sin(i*1.37+j)))}))]));
let tickets=[['Replenish relay stock','Procurement','High','Open'],['Review calibration procedure','Quality','Medium','Open'],['Check flow meter shipment','Operations','High','In progress'],['Prepare monthly stock report','Finance','Low','Done']].map(([title,department,priority,status],i)=>({id:i+1,title,department,priority,status,created:now()}));
let inspections=[50.2,49.9,51.2,25.1,24.8,26].map((reading,i)=>({id:i+1,instrument:'Прибор '+(i+1),reference:i<3?50:25,reading,tolerance:.5,passed:Math.abs(reading-(i<3?50:25))<=.5}));
let evaluations=[],activity=[{action:'seed',detail:'Синтетические данные загружены',created:now()}];
const log=(action,detail)=>activity.unshift({action,detail,created:now()});
const round=x=>Math.round(x*100)/100;
const docs=[
 ['SOP-01','Закупки и склад','Если остаток ниже минимума, отдел закупок создаёт приоритетную заявку и проверяет недельный прогноз спроса.'],
 ['SOP-02','Калибровка','Прибор проходит калибровку, если абсолютное отклонение показания от эталона не превышает допуск. Неисправный прибор изолируют.'],
 ['SOP-03','Работа с заявками','Заявки высокого приоритета рассматривают в течение четырёх рабочих часов. Руководитель назначает ответственного.'],
 ['SOP-04','Обмен ERP','Импорт ERP требует артикул, название, остаток, минимальный запас и цену. Проверка строк выполняется до транзакции.'],
 ['SOP-05','Оценка ИИ','Оценка ответа ИИ: фактическая точность, релевантность, полнота и источники. Сомнительные ответы передают эксперту.'],
 ['SOP-06','Безопасность','Не публикуйте персональные данные, пароли и API-ключи. Внешний ИИ требует настройки.'],
 ['SOP-07','Отчётность','Финансовый отдел ежемесячно выгружает отчёт по складу и продажам с указанием периода и источника.']];
const tokens=t=>String(t).toLowerCase().match(/[\p{L}\p{N}]+/gu)||[];
export function similarity(a,b){const count=s=>{let m=new Map();for(const t of tokens(s))m.set(t,(m.get(t)||0)+1);return m};const x=count(a),y=count(b),norm=m=>Math.sqrt([...m.values()].reduce((s,v)=>s+v*v,0));const den=norm(x)*norm(y);return den?Math.max(0,Math.min(1,[...x].reduce((s,[k,v])=>s+v*(y.get(k)||0),0)/den)):0}
export function seasonalForecast(history){if(!history||history.length<28)throw Error('Недостаточно данных для прогноза');const h=history.map(x=>x.units),test=h.slice(-14),base=h.slice(-21,-14),mae=round(test.reduce((s,x,i)=>s+Math.abs(x-base[i%7]),0)/14);return {history:history.slice(-28),forecast:h.slice(-7),mae,seasonal_naive_mae:mae,holdout_days:14,method:'seasonal naive (browser demo)'}}
function gauge(value){
 const canvas=document.createElement('canvas');canvas.width=canvas.height=240;const ctx=canvas.getContext('2d');ctx.fillStyle='#f8f8f8';ctx.fillRect(0,0,240,240);ctx.strokeStyle='#333';ctx.lineWidth=2;ctx.beginPath();ctx.arc(120,120,100,0,2*Math.PI);ctx.stroke();
 for(let i=0;i<=100;i+=10){const a=(135+i*2.7)*Math.PI/180;ctx.beginPath();ctx.moveTo(120+91*Math.cos(a),120+91*Math.sin(a));ctx.lineTo(120+100*Math.cos(a),120+100*Math.sin(a));ctx.stroke()}
 const a=(135+value*2.7)*Math.PI/180;ctx.strokeStyle='#dc0000';ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(120,120);ctx.lineTo(120+87*Math.cos(a),120+87*Math.sin(a));ctx.stroke();
 const data=ctx.getImageData(0,0,240,240).data;let points=[],max=0;for(let y=0;y<240;y++)for(let x=0;x<240;x++){let i=4*(y*240+x);if(data[i]>150&&data[i+1]<80&&data[i+2]<80){const d=(x-120)**2+(y-120)**2;points.push([x,y,d]);max=Math.max(max,d)}}
 const far=points.filter(p=>p[2]>=max*.95),mean=k=>far.reduce((s,p)=>s+p[k],0)/far.length;let sweep=(Math.atan2(mean(1)-120,mean(0)-120)*180/Math.PI-135+720)%360;if(sweep>355)sweep=0;
 return {reading:Math.round(Math.min(100,sweep/2.7)*10)/10,image:canvas.toDataURL('image/png').split(',')[1]};
}
const clone=x=>JSON.parse(JSON.stringify(x));
const required=(x,msg)=>{if(!x)throw Error(msg)};
export async function demoApi(path,method='GET',body={}){
 if(path==='auth/login'){required(body.username==='demo'&&body.password==='operion-demo','Неверный логин или пароль');signedIn=true;return {username:'demo'}}
 if(!signedIn)throw Error('Необходим вход');
 if(path==='auth/session')return {username:'demo'};
 if(path==='auth/logout'){signedIn=false;return {status:'signed_out'}}
 if(path==='overview')return {inventory_value:products.reduce((s,p)=>s+p.price*p.stock,0),low_stock:products.filter(p=>p.stock<p.minimum).length,open_tickets:tickets.filter(t=>t.status!=='Done').length,quality_rate:round(100*inspections.filter(i=>i.passed).length/inspections.length),daily:sales['P-101'].slice(-28).map((r,i)=>({day:r.day,units:Object.values(sales).reduce((s,h)=>s+h[i+56].units,0)}))};
 if(path==='products')return clone(products);
 if(path.startsWith('forecast/'))return seasonalForecast(sales[decodeURIComponent(path.split('/')[1])]);
 if(path==='import'){required(Array.isArray(body)&&body.length&&body.length<=500,'Ожидается 1–500 строк');required(new Set(body.map(p=>p.sku)).size===body.length,'Дубли артикулов');for(const p of body)required(typeof p.sku==='string'&&p.sku.length>0&&p.sku.length<=40&&typeof p.name==='string'&&p.name.length>0&&p.name.length<=120&&Number.isInteger(p.stock)&&Number.isInteger(p.minimum)&&p.stock>=0&&p.minimum>=0&&Number.isFinite(p.price)&&p.price>=0,'Некорректная строка импорта');const next=new Map(products.map(p=>[p.sku,p]));for(const p of body)next.set(p.sku,{sku:p.sku,name:p.name,stock:p.stock,minimum:p.minimum,price:p.price});products=[...next.values()];log('erp_import',body.length+' строк');return {imported:body.length}}
 if(path==='tickets'&&method==='GET')return clone(tickets);
 if(path==='tickets'&&method==='POST'){required(typeof body.title==='string'&&body.title.trim().length>=3&&body.title.length<=180&&['Procurement','Quality','Operations','Finance'].includes(body.department)&&['Low','Medium','High'].includes(body.priority),'Проверьте данные заявки');const id=Math.max(0,...tickets.map(t=>t.id))+1;tickets.unshift({...body,id,status:'Open',created:now()});log('ticket_created',String(id));return {id}}
 if(path.startsWith('tickets/')&&method==='PATCH'){const t=tickets.find(t=>t.id===Number(path.split('/')[1]));required(t&&['Open','In progress','Done'].includes(body.status),'Некорректная заявка или статус');t.status=body.status;log('ticket_status',t.id+': '+t.status);return {status:t.status}}
 if(path==='inspections'&&method==='GET')return clone(inspections);
 if(path==='inspections'&&method==='POST'){required(body.instrument&&['value','reference','tolerance'].every(k=>Number.isFinite(body[k])&&body[k]>=0&&body[k]<=100),'Введите значения от 0 до 100');const g=gauge(body.value),error=round(Math.abs(g.reading-body.reference)),passed=error<=body.tolerance;inspections.unshift({instrument:body.instrument,reference:body.reference,tolerance:body.tolerance,reading:g.reading,passed});log('inspection',body.instrument);return {...g,error,passed}}
 if(path==='ask'){const sources=docs.map(([id,title,text])=>({id,title,text,similarity:round(similarity(body.question,title+' '+text))})).filter(s=>s.similarity>=.08).sort((a,b)=>b.similarity-a.similarity).slice(0,3);return {answer:sources.length?sources.map(s=>'['+s.id+'] '+s.text).join('\n'):'Релевантный регламент не найден. Обратитесь к специалисту.',sources,mode:sources.length?'browser_retrieval':'abstain'}}
 if(path==='evaluations'&&method==='GET')return clone(evaluations);
 if(path==='evaluations'&&method==='POST'){required(body.question&&body.candidate&&body.reference,'Заполните все поля');const score=Math.round(similarity(body.candidate,body.reference)*1000)/1000;evaluations.unshift({...body,score,created:now()});log('evaluation','Лексическое сравнение сохранено');return {score,method:'Косинусное сходство частот слов (демо)',human_review_required:true}}
 if(path==='audit')return clone(activity);
 throw Error('Неизвестная операция');
}
export function exportDemoCSV(){
 const escape=v=>{let s=String(v);if(/^\s*[=+@-]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"'};
 const csv='\ufeffsku,name,stock,minimum,price\n'+products.map(p=>['sku','name','stock','minimum','price'].map(k=>escape(p[k])).join(',')).join('\n');
 const url=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='inventory.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)
}
