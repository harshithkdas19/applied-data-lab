const $=id=>document.getElementById(id);
const page=location.pathname.split('/').pop().split('.')[0];
const mode=['forecast','retrieval'].includes(page)?page:'demand';
document.querySelector('a[href="'+mode+'.html"]').className='active';
$('source').href='https://github.com/harshithkdas19/applied-data-lab/tree/main/'+mode;
function setup(name,desc,controls,note){
  document.title=name+' · Harshith K Das';
  $('title').textContent=name;
  $('tag').textContent=mode==='retrieval'?'SEARCH QUALITY   /   12 SYNTHETIC CASES':'CAPITAL BIKESHARE   /   WASHINGTON, DC';
  $('intro').textContent=desc;
  $('filters').innerHTML=controls;
  $('notes').innerHTML=note;
}
function select(id,label,opts){
  return '<label>'+label+'<select id="'+id+'">'+opts.map(o=>'<option>'+o+'</option>').join('')+'</select></label>';
}
function metrics(items){
  $('metrics').innerHTML=items.map(([k,v])=>'<article>'+k+'<strong>'+v+'</strong></article>').join('');
}
const sum=a=>a.reduce((s,v)=>s+v,0), avg=a=>sum(a)/a.length;
function chart(title,labels,series){
  const colors=['#007c71','#dc762d','#5262ba'];
  const top=Math.ceil(Math.max(...series.flatMap(s=>s[1]))/40)*40;
  let svg='<svg viewBox="0 0 940 290" role="img" aria-label="'+title+'">';
  for(let i=0;i<=4;i++){
    const y=250-i*58;
    svg+='<path stroke="#dce7e5" d="M48 '+y+'H925"/><text x="4" y="'+(y+5)+'">'+top*i/4+'</text>';
  }
  const x=i=>52+865*i/(labels.length-1);
  labels.forEach((l,i)=>{if(i%Math.ceil(labels.length/12)===0)svg+='<text text-anchor="middle" x="'+x(i)+'" y="277">'+l+'</text>'});
  series.forEach(([name,values],j)=>{
    const points=values.map((v,i)=>x(i)+','+(250-232*v/top));
    svg+='<polyline fill="none" stroke="'+colors[j]+'" stroke-width="3" points="'+points.join(' ')+'"/>';
    values.forEach((v,i)=>{svg+='<circle cx="'+x(i)+'" cy="'+(250-232*v/top)+'" r="3" fill="'+colors[j]+'"><title>'+name+' · '+labels[i]+' · '+v.toFixed(1)+'</title></circle>'});
  });
  $('plot').innerHTML='<h2>'+title+'</h2>'+series.map(([n],j)=>'<b style="color:'+colors[j]+'">● '+n+'</b>').join(' &nbsp; ')+svg+'</svg>';
}
function demand(){
  const year=$('year').selectedIndex,month=$('month').selectedIndex,field=$('group').selectedIndex;
  const rows=lab.hours.filter(([y,m])=>(!year||y===year-1)&&(!month||month===m));
  const count=r=>[r[5],r[6],r[5]-r[6]][field];
  const labels=Array.from({length:24},(_,i)=>String(i).padStart(2,'0')+':00');
  const series=['Days off','Working days'].map((name,f)=>[name,labels.map((_,h)=>{
    const group=rows.filter(r=>r[2]===f&&r[3]===h);
    return sum(group.map(count))/sum(group.map(r=>r[4]));
  })]);
  metrics([['Rentals',sum(rows.map(count)).toLocaleString('en-US')],...series.map(([n,v])=>[n+' · peak',labels[v.indexOf(Math.max(...v))]])]);
  chart('Average rentals per observed hour',labels,series);
}
function forecast(){
  const m=$('period').selectedIndex;
  const rows=lab.pred.filter(r=>!m||+r[0].slice(0,2)===9+m);
  const error=i=>avg(rows.map(r=>Math.abs(r[1]-r[i])));
  metrics([['Last week · MAE',error(2).toFixed(2)],['Model · MAE',error(3).toFixed(2)],['Error reduction',(100*(1-error(3)/error(2))).toFixed(1)+'%']]);
  const days=[...new Set(rows.map(r=>r[0].slice(0,5)))];
  chart('Hourly rentals averaged by day · '+rows.length+' test hours',days,['Actual','Model','Last week'].map((name,i)=>[name,days.map(d=>avg(rows.filter(r=>r[0].startsWith(d)).map(r=>r[[1,3,2][i]])))]));
}
function retrieval(){
  const w=+$('weight').value,rows=lab.results[w];
  $('pct').textContent=w*5+'%';
  const hit=k=>(100*rows.filter(([r])=>r&&r<=k).length/rows.length).toFixed(1)+'%';
  metrics([['Hit @ 1',hit(1)],['Hit @ 3',hit(3)],['Mean reciprocal rank',avg(rows.map(([r])=>r?1/r:0)).toFixed(3)]]);
  $('plot').innerHTML='<h2>Query results</h2><table><tr><th>Question</th><th>Top result</th><th>Word rank</th><th>Blended rank</th></tr>'+rows.map(([r,doc],i)=>'<tr><td>'+lab.cases[i][0]+'</td><td>'+doc+'</td><td>'+(lab.results[0][i][0]||'—')+'</td><td>'+(r||'—')+'</td></tr>').join('')+'</table>';
}
const credit=' · <a href="https://doi.org/10.24432/C5W894">UCI Bike Sharing, H. Fanaee-T</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>';
if(mode==='demand')setup('When do riders need bikes?','Compare working days with weekends and holidays across 2011–2012.',select('year','Year',['Both','2011','2012'])+select('month','Month',['All','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'])+select('group','Riders',['All','Registered','Casual']),'Missing hours are excluded. Peaks reflect system-wide averages.'+credit);
if(mode==='forecast')setup('Can we beat last week?','Compare a 24-hour gradient boosting forecast with rentals at the same hour one week earlier.',select('period','Test window',['Q4 2012','October','November','December']),'Mean absolute error (MAE) is measured in rentals per hour. Predictions were computed offline with monthly refits. Only hours with a weekly baseline are included.'+credit);
if(mode==='retrieval')setup('How do typos affect search?','Blend word and character TF-IDF scores. Move the slider to see which support queries recover their intended passage.','<label>Character weight <input id="weight" type="range" min="0" max="20" value="10"><b id="pct"></b></label>','Precomputed on 12 synthetic cases. A dash means no overlap with the relevant passage. Ties use the worst rank. Run the Python app for custom CSVs.');
const render={forecast,demand,retrieval}[mode];
$('filters').oninput=render;
render();
