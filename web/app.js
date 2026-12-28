'use strict';

const sample = JSON.parse(document.getElementById('sample').textContent);
const el = id => document.getElementById(id);
const fmt = (number, digits = 1) => Number(number.toFixed(digits)).toLocaleString('en-GB', {maximumFractionDigits: digits});
const esc = value => String(value).replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[ch]);
const set = (id, text) => { el(id).textContent = text; };
function stats(...values) {
  el('stats').innerHTML = values.map(([title, value]) => '<div><span>' + esc(title) + '</span><b>' + esc(value) + '</b></div>').join('');
}
function badge(status) {
  const kind = ['PASS','CLEAR','BELOW'].includes(status) ? '' : ['REVIEW','NEAR','WATCH'].includes(status) ? 'info' : 'alert';
  return '<span class="badge ' + kind + '">' + esc(status) + '</span>';
}
function options(id, entries) {
  const select = el(id);
  select.replaceChildren(...entries.map(([value, label]) => new Option(label, value)));
}
function exportRows(filename, columns, rows) {
  const quote = v => {
    let value = String(v ?? '');
    if (typeof v === 'string' && /^[\s]*[=+@\-\t\r\n]/.test(value)) value = "'" + value;
    return '"' + value.replace(/"/g, '""') + '"';
  };
  const csv = [columns, ...rows].map(row => row.map(quote).join(',')).join('\r\n');
  const url = URL.createObjectURL(new Blob(['\ufeff', csv], {type: 'text/csv;charset=utf-8'}));
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
}
function bars(id, items) {
  const ceiling = Math.max(1, ...items.map(x => x[1]));
  el(id).innerHTML = items.map(([title, value, color, label]) => '<div class="chartitem"><div class="row"><span>' + esc(title) + '</span><b>' + esc(label) + '</b></div><div class="bar"><i class="' + color + '" style="width:' + (100 * value / ceiling) + '%"></i></div></div>').join('');
}

const samples=sample.reports;
let current, exportRow;
const dayText=x=>x.toFixed(1)+' days';
function update() {
  const features=current.x.map((v,i)=>+el('x'+i).value);
  const original=features.every((v,i)=>v===current.x[i]);
  const forecast=predict(features,sample);
  const diff=forecast.days-features[0];
  const outside=features.some((v,i)=>v<sample.low[i] || v>sample.high[i]);
  features.forEach((v,i)=>set('x'+i+'Val',v+['','%',' pp','',''][i]));
  const shift=(diff>0?'+':'')+diff.toFixed(1)+' d';
  stats(['Predicted days',forecast.days.toFixed(1)],['80% band (days)',forecast.low+'–'+forecast.high],['Against plan',shift]);
  set('asof',current.id+' · '+current.date);
  const lines=[['Plan',features[0],'',dayText(features[0])],['Model estimate',forecast.days,'accent',dayText(forecast.days)]];
  if(original)lines.push(['Observed finish',current.y,'actual',dayText(current.y)]);
  bars('comparison',lines);
  set('summary',original ? 'The model differs from the observed finish by '+dayText(Math.abs(forecast.days-current.y))+'. Move any slider to explore a different scenario.' : 'Edited scenario. The observed outcome only applies to the original report. Select another report or reset to compare with recorded days.');
  el('bounds').innerHTML='<b>'+(outside?'Outside the training range':original?'Original test report':'Edited scenario')+'</b>'+(outside?'At least one value lies outside the training data. Interpret this estimate with extra caution. ':'')+'Weekly output is measured in percentage points of project completion.';
  exportRow=[current.id,current.date,...features,+forecast.days.toFixed(2),forecast.low,forecast.high,original?current.y:'',outside,original?'original':'edited'];
}
function select() {
  current=samples[+el('report').value];
  current.x.forEach((v,i)=>{el('x'+i).value=v;});
  update();
}
options('report',samples.map((r,i)=>[i,r.id+' · '+r.date]));
el('report').onchange=select;
for(let i=0;i<5;i++)el('x'+i).oninput=update;
const mae=fn=>samples.reduce((sum,r)=>sum+Math.abs(fn(r)-r.y),0)/samples.length;
const plan=mae(r=>Math.max(0,r.x[0])), forest=mae(r=>predict(r.x,sample).days);
bars('benchmark',[['Plan',plan,'',plan.toFixed(2)+' days'],['Random forest',forest,'actual',forest.toFixed(2)+' days']]);
el('export').onclick=()=>exportRows('construction-forecast.csv',
 ['project','as_of','plan_days','progress_pct','weekly_output_pp','open_actions','lost_days','estimate_days','low_days','high_days','observed_days','outside_training_range','source'],[exportRow]);
el('reset').onclick=()=>{el('report').value=0;select();};
el('reset').onclick();
