import {language,lang,t,num} from '../i18n/index.js';
const $=id=>document.getElementById(id);
const l=(en,vi)=>lang==='vi'?vi:en;
const ids=['EV-01','EV-02','EV-03','EV-04'];
let point=ids.includes(localStorage.getItem('bay'))?localStorage.getItem('bay'):'EV-03', state, serial=0, busy=false;
const clock=x=>String(Math.floor(x/60)).padStart(2,'0')+':'+String(x%60).padStart(2,'0');
const status=r=>r.state==='NORMAL'?(r.current_a?l('Charging','Đang sạc'):r.charger_id==='EV-04'?l('Available','Còn trống'):l('Waiting','Đang chờ')):r.state==='WARNING'?l('Check','Kiểm tra'):l('Paused','Đã ngắt');
function bike(color,empty,alarm){
 return `<svg viewBox="0 0 160 118" aria-hidden="true"><ellipse cx="80" cy="103" rx="69" ry="8" fill="#294759" opacity=".12"/>
 <path d="M112 97h36" stroke="#7993a3" stroke-width="6" stroke-linecap="round"/><rect x="120" y="12" width="22" height="83" rx="5" fill="#426075"/>
 <rect x="116" y="7" width="30" height="51" rx="7" fill="white" stroke="#879dac" stroke-width="2"/>
 <rect x="121" y="12" width="20" height="17" rx="4" fill="${alarm?'#b2411c':'#148470'}"/>
 <path fill="#fff" d="M132 13l-6 9h5l-2 6 8-10h-6z"/>
 <circle cx="131" cy="43" r="9" fill="#cbd9df"/><path stroke="#254660" stroke-width="3" d="M128 40v5m6-5v5"/>
 ${empty?'<path d="M18 40h75v53H18z" fill="none" stroke="#95acb9" stroke-dasharray="5 5" stroke-width="2"/><text x="55" y="78" font-size="34" fill="#7996a5" text-anchor="middle">P</text>':`
 <path d="M131 45q28 47-7 44L91 57" fill="none" stroke="#2f485a" stroke-width="4"/>
 ${[36,103].map(x=>`<circle cx="${x}" cy="89" r="16" fill="#203847"/><circle cx="${x}" cy="89" r="9" fill="#d5e0e5"/><circle cx="${x}" cy="89" r="5" fill="#627986"/>`).join('')}
 <path d="M103 89L86 39l-12-16m7 12H68" fill="none" stroke="#2c4253" stroke-width="5" stroke-linecap="round"/>
 <ellipse cx="73" cy="22" rx="7" ry="5" fill="#405e71"/>
 <path d="M15 80q1-21 19-22h25l7 18h14q10-7 2-30l11-2 10 24q-11 1-15 16h-31l-8-5z" fill="${color}" stroke="#233e51" stroke-width="2"/>
 <path d="M23 58q0-8 7-8h30q8 0 6 10H26z" fill="#273f50"/><path d="M27 66h21M58 79h22" stroke="#fff" stroke-opacity=".6" stroke-width="3" stroke-linecap="round"/>
 <path d="M84 79q18-22 37 0z" fill="${color}" stroke="#233e51" stroke-width="2"/><rect x="80" y="32" width="20" height="14" rx="6" fill="${color}" stroke="#233e51" stroke-width="2"/><path d="M97 35v8" stroke="#ffea99" stroke-width="5"/><path stroke="#f15b42" stroke-width="5" d="M18 65v7"/>`}
 </svg>`;
}
function put(id,v){if($(id).textContent!==v)$(id).textContent=v}
function labels(){
 document.documentElement.lang=lang;
 const text={
 simulation:l('Simulation Mode','Chế độ mô phỏng'),engineering:l('Engineering View ↗','Góc kỹ thuật ↗'),locale:l('VI','EN'),
 location:l('Campus residences   /   Lot A','Ký túc xá   /   Bãi A'),title:l('Check your charging spot','Theo dõi điểm sạc của bạn'),
 lead:l('See how your scooter is charging and get an alert if a reading looks unusual.','Xem tình trạng sạc xe máy điện và nhận cảnh báo khi số đo bất thường.'),
 demo:l('▶  Guided Demo','▶  Xem trình diễn'),map:l('Charging map','Sơ đồ bãi sạc'),guide:l('Select a spot to follow it.','Chọn vị trí để theo dõi.'),
 chosen:l('Your spot','Vị trí bạn chọn'),contact:l('Contact the attendant','Liên hệ người trực'),repair:l('Manager · Verify repair','Quản lý · Xác minh sửa chữa'),
 history:l('Recent activity','Hoạt động gần đây'),more:l('Event history →','Lịch sử sự kiện →'),close:l('Close','Đóng'),
 note:l('Simulation only · No real equipment is connected. Readings may be inaccurate. Alerts appear while this page is open.','Chỉ mô phỏng · Không kết nối thiết bị thật. Số đo có thể sai. Thông báo hiển thị khi trang đang mở.')};
 Object.entries(text).forEach(([id,v])=>put(id,v));
}
function select(id){point=id;localStorage.setItem('bay',point);render()}
for(const id of ids){
 const b=document.createElement('button');b.className='bay';b.id=id;b.onclick=()=>select(id);$('bays').append(b)
}
function render(){
 if(!state)return;
 const frame=state.history.at(-1), rows=ids.map(id=>frame.points[id].C), r=frame.points[point].C;
 const stopped=['ISOLATED','RECOVERY'].includes(r.state), warn=r.state!=='NORMAL';
 rows.forEach((x,i)=>{
   const b=$(x.charger_id), flag=x.state!=='NORMAL';
   b.setAttribute('aria-pressed',x.charger_id===point);b.classList.toggle('warn',flag);
   const mark=x.charger_id+bike(['#238c91','#e59534','#5178db','#488b86'][i],i===3,flag)+'<span class="tag">'+(flag?'! ':'')+status(x)+'</span>';
   if(b.mark!==mark){b.innerHTML=mark;b.mark=mark}
 });
 put('name',point);put('free',l('Free','Trống')+' · '+(rows[3].state==='NORMAL'?'EV-04':'—'));
 put('status',status(r));$('status').classList.toggle('warn',warn);
 put('toggle',(state.running?l('Pause clock','Dừng đồng hồ'):frame.tick>=900?t('reset'):l('Run clock','Chạy đồng hồ'))+' · '+clock(frame.tick));
 const elapsed=state.history.filter(f=>f.points[point].C.current_a>0).length;
 $('meter').innerHTML='<div>'+l('Sensor reading','Nhiệt độ đo')+'<b>'+num(r.sensor_c)+' °C</b></div><div>'+l('Charging · mm:ss','Thời gian · phút:giây')+'<b>'+clock(elapsed)+'</b></div>';
 const reason=r.decision_snapshot?.reason||r.reason;
 const why=reason==='SENSOR_SUSPECT'?l('The sensor stayed cooler than expected while power was flowing.','Cảm biến báo nhiệt độ thấp hơn dự kiến khi đang có dòng sạc.'):t(reason);
 let msg=stopped?why+' '+l('Charging stays off until the attendant verifies maintenance.','Điểm sạc tiếp tục ngắt cho đến khi người trực xác minh sửa chữa.'):warn?why:point==='EV-04'?l('This spot is empty. No scooter is drawing power.','Vị trí còn trống. Chưa có xe sử dụng điện.'):l('Leave this page open to follow your spot while you’re in class.','Giữ trang này mở để theo dõi xe trong lúc bạn đi học.');
 $('advice').classList.toggle('warn',warn);
 $('advice').innerHTML='<b>'+(stopped?l('Charging paused automatically','Hệ thống đã tự ngắt sạc'):warn?l('Checking unusual readings','Đang kiểm tra số đo'):l('No current alert','Chưa có cảnh báo'))+'</b>'+msg;
 $('repair').hidden=!r.recovery_ready;
 const incident=rows.find(x=>x.state!=='NORMAL');
 $('story').hidden=!state.demo&&!incident;
 $('story').classList.toggle('warn',!!incident);
 const cause=incident?.decision_snapshot?.reason; const detail=cause==='SENSOR_SUSPECT'?l('Sensor cooler than expected. ','Cảm biến báo thấp hơn dự kiến. '):cause?t(cause)+'. ':'';
 if(!$('story').querySelector('span'))$('story').innerHTML='<span id="storyText"></span>'; put('storyText',incident?incident.charger_id+' · '+status(incident)+' — '+(incident.state==='WARNING'?l('Checking an unusual reading.','Đang kiểm tra số đo bất thường.'):detail+l('Notify the attendant.','Báo cho người trực.')):state.demo&&frame.tick<=300?l('A student parks at EV-03 before class. Charging will begin shortly.','Một sinh viên đỗ xe tại EV-03 trước giờ học. Xe sắp bắt đầu sạc.'):state.demo&&state.events.some(e=>e.reason==='MANUAL_VERIFIED'&&e.policy==='C')?l('The attendant verified maintenance. Follow the new readings.','Người trực đã xác minh. Theo dõi số đo tiếp theo.'):l('A student plugs in at EV-03 and heads to class. Watch what happens to the sensor reading.','Một sinh viên cắm sạc tại EV-03 rồi đi học. Hãy theo dõi nhiệt độ cảm biến.'));
 if(!incident)$('story').querySelector('button')?.remove();
 if(incident){
   const link=$('story').querySelector('button')||document.createElement('button');link.textContent=l('View spot ↓','Xem vị trí ↓');
   link.onclick=()=>{select(incident.charger_id);document.querySelector('.info').scrollIntoView({block:'center'})};
   if(!link.isConnected)$('story').append(link);
 }
 const events=state.events.filter(e=>e.policy==='C').slice(-5).reverse();
 $('events').innerHTML=events.map(e=>'<div>'+clock(e.tick)+' · <b>'+e.charger_id+'</b> · '+t(e.state)+' — '+t(e.reason)+'</div>').join('')||l('No changes to report in this session.','Phiên này chưa có thay đổi trạng thái.');
}
async function load(action='',body={}){
 if(busy)return;
 busy=!!action;
 const id=++serial;
 try{
  const since=state?.history.at(-1).tick||0;
  const res=await fetch('/api/'+(action||'state?since='+since+'&run_id='+(state?.run_id||'')),action?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{});
  if(!res.ok)throw Error();
  const next=await res.json();if(id!==serial)return;
  if(!action&&next.run_id===state?.run_id)next.history=state.history.slice(0,next.history[0].tick-1).concat(next.history);
  state=next;$('error').hidden=true;render()
 }catch{if(id===serial){put('error',t('error'));$('error').hidden=false}}
 finally{if(action)busy=false}
}
$('locale').onclick=()=>{language(l('vi','en'));labels();render()};
$('demo').onclick=()=>{point='EV-03';localStorage.setItem('bay',point);load('guided')};
$('toggle').onclick=()=>state&&load(state.running?'pause':state.history.length>=900?'reset':'start');
const dialog=document.querySelector('dialog');
function openDialog(repair){
 const target=point,run=state.run_id;
 put('dialogTitle',point+' · '+$(repair?'repair':'contact').textContent);
 put('message',repair?l('Confirm that the simulated fault has been repaired. This allows charging to resume on the next step.','Xác nhận sự cố mô phỏng đã được sửa. Thao tác cho phép sạc lại ở bước kế tiếp.'):l('Visit the dormitory duty desk. Give the attendant the lot, spot number and the alert shown here. This simulation does not send messages.','Đến bàn trực ký túc xá. Báo tên bãi, mã vị trí và thông báo trên màn hình. Mô phỏng không gửi tin nhắn.'));
 $('confirm').hidden=!repair;put('confirm',t('recover'));dialog.returnValue='';
 dialog.onclose=()=>{if(repair&&dialog.returnValue==='yes'&&state.run_id===run)load('recover',{policy:'C',charger_id:target})};
 dialog.showModal()
}
$('contact').onclick=()=>state&&openDialog(false);$('repair').onclick=()=>openDialog(true);
labels();async function poll(){if(!document.hidden)await load();setTimeout(poll,state?.running?500:2000)}poll();
