'use strict';
/* First drive. The engine owns all motion and mission state. This adapter
   handles device input, display, sound and isolated browser snapshots only. */
const $=id=>document.getElementById(id);
launch([...window.habitat,...(window.detailLayers||[]),...(window.localSurface||[]),...trailSources,S5.BaseColor,S5.ORM,S5.DustMudWet]).catch(err=>{
 $('loading').hidden=false;
 $('loading').textContent='تعذّر تشغيل العرض ثلاثي الأبعاد\n'+err.message;
 console.error(err);
});
async function launch(images){
 const e=new WebAssembly.Instance(new WebAssembly.Module(Uint8Array.from(atob(binary),c=>c.charCodeAt(0)))).exports;
 e.selectCar(fleetID);e.region(regionID);
 let loop=null;
 if(freeRide){
  const t=window.traverse;
  if(!t||t.id!==regionID)throw Error('Missing terrain package');
  const write=(mode,str,size)=>{
   const raw=atob(str);
   if(raw.length!==size)throw Error('Invalid terrain grid');
   const buf=new Uint8Array(e.memory.buffer,e.field(mode),size);
   for(let j=0;j<size;j++)buf[j]=raw.charCodeAt(j);
  };
  const n=atob(t.route).length/12;
  if(!Number.isInteger(n)||n<2||n>4096)throw Error('Invalid route');
  write(0,t.height,2017**2*2);write(1,t.road,2017**2);write(2,t.route,n*12);
  if(!e.explore(n,t.scale))throw Error('Invalid world');
  loop=new Float32Array(e.memory.buffer,e.field(2),3*n);
  canvasTag();
  function canvasTag(){$('view').dataset.mode='explore'}
 }
 document.title='Ridgebound / '+regionName;
 const labels=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
 while(labels.nextNode()){let t=labels.currentNode;if(!['SCRIPT','STYLE'].includes(t.parentElement.tagName))t.data=t.data.replaceAll('BLACKPINE',regionName)}
 $('vehicleName').textContent=currentCar.name.toUpperCase();
 e.start();
 const v=new Float32Array(e.memory.buffer,e.status(),98),draw=await createView($('view'),e,images);
 window.detailLayers=null;window.habitat=null;window.localSurface=null;
 if(freeRide)window.traverse=null;
 const bytes=new Uint8Array(e.memory.buffer,e.record(),e.bytes());
 const prefix=freeRide?'rb.worlds.v1.'+regionID+'.'+fleetID+'.':regionID?'rb.exp.'+regionID+'.'+fleetID+'.':fleetID?'ridgebound.trial.fleet.'+fleetID+'.':'ridgebound.trial.blackpine.s5.v2.', keys=new Set();
 const get=(key,fallback='')=>{try{return localStorage.getItem(prefix+key)??fallback}catch{return fallback}};
 const put=(key,value)=>{try{localStorage.setItem(prefix+key,value);return true}catch{return false}};
 let ar=(new URLSearchParams(location.search).get('lang')||get('lang','ar'))==='ar';
 const t=(a,b)=>ar?a:b, clamp=(x,lo,hi)=>Math.min(hi,Math.max(lo,x));
 const slots=()=>clamp(parseInt(get('slot','1'),10)||1,1,5);
 let slot=slots(),serial=0,savedUntil=0,lastSave=0,paused=false,drill=false,hold=null;
 let beams=true;
 let sound=get('sound','on')!=='off',orbit=0,distance=6.45,camera=false,prevX=0,time=0,acc=0;
 let last=performance.now(),lastPaint=0,call='KeyE',intro=0,padButtons=[],padMode=false;
 const map=$('map').getContext('2d'),say=(id,text)=>{if($(id).textContent!==text)$(id).textContent=text};
 function message(txt){say('save',txt);say('statusLine',txt);savedUntil=performance.now()+2700}
 function decode(raw){
  if(!raw)return 0;
  try{
   const unpacked=atob(raw);if(unpacked.length>bytes.length)return 0;
   for(let i=0;i<unpacked.length;i++)bytes[i]=unpacked.charCodeAt(i);
   return e.decode(unpacked.length);
  }catch{return 0}
 }
 function save(){
  if(drill)return false;
  e.status();const next=serial+1,key=slot+'.'+(next%2);
  e.capture(next);
  if(e.check()!==next){message(t('تعذّر التحقق من الحفظ','Invalid snapshot'));return false}
  const encoded=btoa(String.fromCharCode(...bytes));
  if(!put(key,encoded)||decode(get(key))!==next){
   message(t('تعذّر الحفظ على هذا الجهاز','Local save unavailable'));return false
  }
  serial=next;e.ack();lastSave=v[24];put('slot',String(slot));
  message(t('تم الحفظ والتحقق  ·  خانة '+slot,'Saved & verified  /  '+slot));return true;
 }
 function load(index,empty=false){
  const a=get(index+'.0'),b=get(index+'.1'),na=decode(a),nb=decode(b),best=Math.max(na,nb);
  if(best===0&&!empty){message(t('لا يوجد حفظ سليم في الخانة','No valid record in this slot'));return false}
  e.start();
  if(best){decode(na>nb?a:b);if(!e.restore())return false;}
  serial=best;slot=index;drill=false;hold=null;e.status();acc=0;lastSave=v[24];put('slot',String(slot));
  if((a&&!na)||(b&&!nb))message(best?t('استعدنا النسخة الاحتياطية','Recovered backup'):t('ملف غير صالح، بدأت تجربة جديدة','No valid backup, starting over'));
  else if(best)message(t('استعدنا الرحلة  ·  فرامل التثبيت مفعلة','Trail restored  /  Parking brake on'));
  else say('statusLine',t('خانة جديدة','New slot'));
  return true;
 }
 load(slot,true);intro=v[12]===0&&v[0]===0?1:0;
 function sandbox(){
  if(!drill){
   e.capture(serial+1);hold=bytes.slice();drill=true;e.act(5);e.status();say('save','');
  }else{
   bytes.set(hold);e.start();e.restore();e.status();drill=false;hold=null;
   message(t('رجعت إلى الرحلة','Returned to journey'))
  }
  orbit=0;acc=0;intro=0;
 }
 let audio,motor,filter,volume,rush;
 function unlock(){
  if(!sound)return;
  if(audio){if(audio.state==='suspended')audio.resume().catch(()=>{});return}
  if(!window.AudioContext)return;
  audio=new AudioContext();motor=audio.createOscillator();motor.type='sawtooth';
  volume=audio.createGain();volume.gain.value=0;filter=audio.createBiquadFilter();
  filter.type='lowpass';filter.frequency.value=130;
  motor.connect(filter).connect(volume).connect(audio.destination);motor.start();
  const data=audio.createBuffer(1,audio.sampleRate*2,audio.sampleRate),samples=data.getChannelData(0);
  let val=0;for(let i=0;i<samples.length;i++)samples[i]=val=val*.91+(Math.random()-.5)*.23;
  const noise=audio.createBufferSource();noise.buffer=data;noise.loop=true;rush=audio.createGain();rush.gain.value=0;
  noise.connect(rush).connect(audio.destination);noise.start();
 }
 function engineSound(gas){
  if(!audio)return;
  const now=audio.currentTime,enabled=sound&&!paused&&!document.hidden;
  motor.frequency.setTargetAtTime(v[7]/20,now,.08);
  filter.frequency.setTargetAtTime(105+v[7]*.058,now,.12);
  volume.gain.setTargetAtTime(enabled?.031+Math.abs(gas)*.032:0,now,.085);
  rush.gain.setTargetAtTime(enabled?Math.min(.21,Math.abs(v[6])*.006+v[11]*.46+v[19]/320000):0,now,.06);
 }
 function click(name='confirm'){
  if(!sound)return;
  const fx=new Audio('../../Ridgebound_Final/assets/audio/UI_'+name+'.wav');fx.volume=.43;fx.play().catch(()=>{});
 }
 function label(){
  document.documentElement.lang=ar?'ar':'en';document.documentElement.dir=ar?'rtl':'ltr';
  $('shortcuts').replaceChildren();
  const pairs=[['KeyL','L','نسبة منخفضة','Low range'],['KeyF','F','ونش','Winch'],['KeyQ','Q','سحب مستمر','Hold to pull'],
   ['KeyR','R','استعادة','Recover'],['F5','F5','حفظ','Save'],['F8','F8',drill?'إنهاء التدريب':'تدريب الونش',drill?'End drill':'Winch drill'],
   ['Escape','Esc','القائمة','Pause']];
  for(const [code,k,arabic,english] of pairs){
   if(freeRide&&['KeyF','KeyQ','F8'].includes(code))continue;
   const btn=document.createElement('button'),cap=document.createElement('kbd');cap.textContent=k;
   btn.append(cap,t(arabic,english));
   if(code==='KeyQ'){
    btn.onpointerdown=ev=>{unlock();btn.setPointerCapture(ev.pointerId);keys.add(code)};
    btn.onlostpointercapture=btn.onpointerup=()=>keys.delete(code);
   }else btn.onclick=()=>{unlock();press(code)};
   $('shortcuts').append(btn)
  }
 }
 function panel(focus=0){
  say('title',drill?t('تدريب الإنقاذ','Recovery drill'):t('استراحة  /  خانة '+slot,'Paused  /  Slot '+slot));
  const items=[
   [t('متابعة','Resume'),()=>pause(false)],
   [t('تبديل الكاميرا','Switch view'),()=>{press('KeyV');pause(false)}],
   [drill?t('العودة للرحلة','Exit drill'):t('تدريب الونش','Winch drill'),()=>{press('F8');pause(false)}],
   [t('الخانة التالية  ·  F6','Next slot  ·  F6'),()=>{press('F6');panel(3)}],
   [t('حفظ الآن  ·  F5','Save  ·  F5'),()=>press('F5')],
   [t('استعادة الحفظ  ·  F9','Load  ·  F9'),()=>{press('F9');panel(5)}],
   [sound?t('كتم الصوت','Mute'):t('تشغيل الصوت','Unmute'),()=>{sound=!sound;put('sound',sound?'on':'off');unlock();panel(6)}],
   [t('English','العربية'),()=>{ar=!ar;put('lang',ar?'ar':'en');label();panel(7)}],
   [t('إعادة الرحلة','Restart journey'),()=>{if(drill)return;
    if(confirm(t('بدء رحلة جديدة في هذه الخانة؟','Start over in this slot?'))){
     e.start();e.status();save();pause(false);
    }}],
   [t('معرض المركبات','Vehicle gallery'),()=>{if(!drill&&!save())return;location.href='../../index.html?car='+fleetID+'&map='+regionID}],
   [t('قائمة اللعبة الأصلية','Main menu'),()=>{if(!drill&&!save())return;location.href='menu.html'}]
  ];
  if(freeRide)items[2]=[t('خريطة التضاريس','World map'),()=>{if(save())location.href='../../Worlds.html?car='+fleetID+'&map='+regionID}];
  $('buttons').replaceChildren();
  items.forEach(([text,fn],i)=>{
   let btn=document.createElement('button');btn.textContent=text;btn.onclick=fn;
   if(drill&&[3,4,5,8].includes(i))btn.disabled=true;
   $('buttons').append(btn)
  });
  $('buttons').children[focus]?.focus();
  say('keys',t('WASD للقيادة، مسافة للكبح، E للحمولة، H لتثبيت المركبة، N للحياد، L للنسبة المنخفضة، F للربط والفصل، C للمرساة التالية، Q للسحب و Z للإرخاء. اسحب بالفأرة لتدوير الكاميرا. استخدم R للعودة لآخر موقع آمن.','B headlights · WASD drive · Space brake · E cargo · H park · N neutral · L low range · F hook / detach · C next anchor · Q reel in · Z pay out · R recover · Drag to orbit.')+
    '  |  RT / LT  ·  LS  ·  A / B  ·  X / Y  ·  RB / LB');
 }
 function pause(on){
  paused=on;$('pause').hidden=!on;keys.clear();camera=false;engineSound(0);
  if(on)panel();last=performance.now();acc=0;
 }
 function press(key){
  if(['Escape','KeyP'].includes(key)){pause(!paused);return}
  if(key==='KeyB'){beams=!beams;return}
  if(key==='KeyV'){distance=distance<9?10:6.45;return}
  if(key==='F8'){if(freeRide)return;sandbox();label();click('step');return}
  if(['F5','F6','F9'].includes(key)&&drill){message(t('التدريب معزول عن الحفظ','Drill is isolated'));return}
  if(key==='F5'){save();return}
  if(key==='F6'){if(save()){load(slot%5+1,true);message(t('الخانة ','Slot ')+slot)}return}
  if(key==='F9'){load(slot);return}
  if(paused)return;
  const id={KeyE:1,KeyF:2,KeyL:3,KeyR:4,KeyH:6,KeyC:7,KeyN:8}[key];
  if(id){e.act(id);e.status();click(id===1||id===2?'vehicle':'step');if(v[28]&&!drill)save()}
 }
 function tab(d){
  const items=[...$('buttons').children].filter(i=>!i.disabled);
  items[(Math.max(0,items.indexOf(document.activeElement))+items.length+d)%items.length]?.focus()
 }
 window.addEventListener('keydown',ev=>{
  if(ev.ctrlKey||ev.metaKey||ev.altKey)return;
  const key=ev.code;
  if(paused&&(key==='Space'||key==='Enter'))return;
  if(!/^(Key[WASDEQZRNFCLHVPB]|Arrow(Up|Down|Right|Left)|Space|Escape|F[5689])$/.test(key))return;
  ev.preventDefault();if(ev.repeat)return;unlock();padMode=false;
  if(paused&&key.startsWith('Arrow')){tab(({ArrowUp:-2,ArrowDown:2,ArrowRight:ar?-1:1,ArrowLeft:ar?1:-1})[key]);return}
  if(!paused)keys.add(key);
  press(key);
  if(paused&&['F9','F8','F6'].includes(key))panel()
 });
 window.addEventListener('keyup',ev=>keys.delete(ev.code));
 $('call').onclick=()=>{unlock();press(call)};
 $('pauseKey').onclick=()=>{unlock();pause(true)};
 $('view').onpointerdown=ev=>{unlock();camera=true;prevX=ev.clientX;$('view').setPointerCapture(ev.pointerId)};
 $('view').onpointermove=ev=>{if(camera){orbit+=(ev.clientX-prevX)*.007;prevX=ev.clientX}};
 $('view').onlostpointercapture=()=>camera=false;
 document.oncontextmenu=ev=>ev.preventDefault();
 addEventListener('blur',()=>{keys.clear();camera=false;if(!paused)pause(true)});
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&!drill)save()});
 addEventListener('pagehide',()=>{if(!drill)save()});
 function gamepad(){
  const p=Array.from(navigator.getGamepads?.()||[]).find(Boolean);
  if(!p){padButtons=[];return null}
  const edges=p.buttons.map(b=>b.pressed);
  for(let i=0;i<edges.length;i++)if(edges[i]&&!padButtons[i]){
   padMode=true;
   if(i===9)pause(!paused);
   else if(paused){if(i===0)document.activeElement?.click();if(i===1)pause(false);if(i>=12&&i<=15)tab([-2,2,ar?1:-1,ar?-1:1][i-12])}
   else press(({0:'KeyE',2:'KeyF',3:'KeyL',11:'KeyV',12:'KeyR',13:'KeyH',14:'KeyB',15:'KeyC'})[i]);
  }
  padButtons=edges;return p;
 }
 function radar(){
  const c=map,x=v[0],y=v[1],a=v[3],cos=Math.cos(a),sin=Math.sin(a);
  c.clearRect(0,0,324,324);c.save();c.translate(162,162);
  c.fillStyle='#101b18e5';c.arc(0,0,162,0,Math.PI*2);c.fill();c.clip();
  c.strokeStyle='#a2bea335';c.lineWidth=1.45;
  for(let i=-160;i<=160;i+=40){c.beginPath();c.moveTo(-160,i);c.lineTo(160,i);c.moveTo(i,-160);c.lineTo(i,160);c.stroke()}
  c.save();c.translate(0,50);c.rotate(-a);c.scale(1.32,1.32);
  if(freeRide){
   c.beginPath();
   for(let j=0;j<loop.length;j+=3)c.lineTo(loop[j+1]-y,x-loop[j]);
   c.closePath();c.lineWidth=9;c.strokeStyle='#efb46a';c.stroke();
   c.fillStyle='#f3efe5';c.fillRect(loop[1]-y-6,x-loop[0]-6,12,12);
  }else{
  if(Math.abs(x-477)<195){c.fillStyle='#367084';c.fillRect(-170, x-486,340,18)}
  for(const path of [1,0]){
   c.beginPath();for(let i=Math.floor(x-180);i<x+190;i+=2){
    if(i<0||i>1200)continue;c.lineTo(e.road(i,path)-y,x-i)
   }
   c.lineWidth=path?9:10;c.strokeStyle=path?'#a4bca2':'#efb46a';c.stroke();
  }
  for(const i of [0,275,442,693,1030,1200]){
   for(let k=0;k<=(i===442?1:0);k++){
    let yy=e.road(i,k)-y;c.fillStyle='#fffbea';c.fillRect(yy-5,x-i-5,10,10)
   }
  }
  }
  c.restore();c.fillStyle='#ffb150';c.strokeStyle='#162424';c.lineWidth=4;
  c.beginPath();c.moveTo(0,27);c.lineTo(16,63);c.lineTo(0,57);c.lineTo(-16,63);c.closePath();c.fill();c.stroke();
  c.fillStyle='#e0e6d9';c.font='bold 22px sans-serif';c.textAlign='center';c.fillText('N',-135*cos,135*sin+8);
  c.restore();c.beginPath()
 }
 const en=['','Supplies secured','Stop first','Return to the sawmill','Unload at the camp','Delivery complete   +180 CR','Cable attached','Winch detached','No clear anchor within 32 m','Back on the trail','Press F, then hold Q','Motor cooling down','Winch ready','Pass all four waypoints','Reverse or press R to recover'];
 const arab=['','ثُبّتت الحمولة','توقّف أولاً','عُد إلى المنشرة','التفريغ عند المخيم','اكتمل التسليم، ربحت 180 رصيداً تجريبياً','الونش موصول','تم فصل الونش','لا توجد مرساة أمامك ضمن 32 م','عدت إلى الطريق','اضغط F ثم استمر بالضغط على Q','الونش قيد التبريد','الونش جاهز','مرّ بنقاط العبور الأربع','تراجع أو اضغط R للاستعادة'];
 function hud(now){
  const x=v[0],stage=v[12],hook=v[18]>=0,atCamp=Math.hypot(x-1200,v[1])<10;
  say('alert',(ar?arab:en)[v[27]]||'');if(savedUntil<now)say('save','');
  say('objective',drill?t('تدريب الانتشال','Winch training'):stage===0?t('تحميل المؤن عند المنشرة','Collect the supplies'):stage===2?t('تم إمداد المخيم','Camp resupplied'):t('أوصل المؤن إلى مخيم المراقبة','Resupply the fire lookout'));
  say('profile',drill?t('تدريب دون حفظ','Unsaved drill'):t('الخانة '+slot+'   ·   '+v[13]+' رصيد','Slot '+slot+'   /   '+v[13]+' CR'));
  say('left',t('المتبقي ','Left ')+(stage===2?0:Math.max(0,Math.round(1200-x)))+t(' م',' m'));
  say('gates',t('عبور '+v[22]+' من 4','Gates '+v[22]+' / 4'));
  $('progress').style.width=clamp(stage===2?100:x/12,0,100)+'%';
  say('kph',String(Math.round(Math.abs(v[6])*3.6)).padStart(2,'0'));
  say('range',v[15]?'P':v[17]?'N':v[6]<-.12?'R':v[16]?'L':v[14]);
  say('gear',v[16]?'4L':'4H');say('rpm',Math.round(v[7]/10)*10+' RPM');
  say('load',stage===1?'350 KG':stage===2?'+180 CR':'0 KG');
  $('tach').firstElementChild.style.width=v[7]/42+'%';
  say('cable',hook?Math.round(v[21])+' M   ·   '+(v[19]/1000).toFixed(1)+' kN   ·   '+Math.round(v[20]*100)+'% HEAT':'');
  say('terrain',v[11]>.03?t('مياه ','Water ')+Math.round(v[11]*100)+t(' سم',' cm'):v[9]>.21?t('طين ','Mud ')+Math.round(v[8]*100)+t(' سم',' cm'):v[23]===2&&x<670?t('الممر المرتفع','High trail'):regionID===1?t('طريق ثلجي','Snow trail'):regionID===2?t('وادي الرمال','Sand wash'):regionID===3?t('ضفة طينية','Tidal silt'):t('طريق الغابة','Logging road'));
  let btn='',hint='';call='KeyE';
  if(stage===0){
   if(Math.hypot(x,v[1])<=8)btn=t('ثبّت الحمولة  ·  350 كغ','Secure cargo  ·  350 kg');
   else {btn=t('العودة إلى المنشرة','Return to sawmill');call='KeyR'}
  }else if(stage===2){hint=t('اكتمل التسليم  ·  180 رصيداً تجريبياً','Delivered   /   +180 trial credits')}
  else if(atCamp)btn=t('تسليم المؤن','Unload supplies');
  else if(hook){hint=v[29]?t('انتظر تبريد الونش','Let the winch cool'):t('اسحب بالضغط على Q  ·  أرخِ الحبل بالضغط على Z','Hold Q to pull   /   Z to pay out');btn=t('فصل الونش','Detach winch');call='KeyF'}
  else if(x>360&&x<660&&Math.abs(v[1]-e.road(x,0))<8){btn=t('ربط الونش','Attach winch');call='KeyF'}
  else if(x>255&&x<368)hint=t('يساراً للطريق المرتفع  ·  يميناً للمخاضة','Left for high trail   /   Right for ford');
  else if(v[15])hint=t('اضغط W للتحرك أو S للرجوع','W to drive   /   S to reverse');
  else if(v[17])hint=t('اضغط N للخروج من الحياد','N to engage drive');
  else if(v[22]<4&&x>[275,442,693,1030][v[22]]+9)hint=t('فاتتك نقطة عبور، راجع الخريطة','Return to the missed waypoint');
  else if(x>1140)hint=t('خفف السرعة عند المخيم','Slow down at camp');
  if(freeRide){
   let nearest=Infinity,k=0;
   for(let j=0;j<loop.length;j+=3){
    const dist=(x-loop[j])**2+(v[1]-loop[j+1])**2;
    if(dist<nearest){nearest=dist;k=j}
   }
   say('objective',t('تجوّل حر  ·  الحلقة الخارجية','Explore  /  Perimeter'));
   say('left',t('البعد عن الحلقة ','Trail offset ')+Math.round(Math.sqrt(nearest))+' m');
   say('gates',t('الارتفاع ','Height ')+Math.round(v[2])+' m');
   $('progress').style.width=(100*k/loop.length)+'%';
   say('terrain',v[11]>.03?t('مياه','Water'):nearest<16?t('مسار ترابي','Trail'):t('خارج المسار','Off road'));
   call='KeyR';btn=nearest>90?t('عودة إلى الحلقة','Recover to trail'):'';
   hint=v[15]?t('اضغط W للتحرك أو S للرجوع','W to drive   /   S to reverse'):'';
  }
  say('call',btn?(padMode?({KeyE:'A',KeyF:'X',KeyR:'↑'})[call]:call.slice(-1))+'   /   '+btn:'');
  say('hint',hint);radar();
 }
 function frame(now){
  let delta=Math.max(0,Math.min(.125,(now-last)/1000));last=now;
  const pad=gamepad();
  if(!paused){
   const held=(a,b)=>keys.has(a)||keys.has(b)?1:0;
   const gas=clamp(held('KeyW','ArrowUp')-held('KeyS','ArrowDown')+(pad?.buttons[7]?.value||0)-(pad?.buttons[6]?.value||0),-1,1);
   const axis=i=>Math.abs(pad?.axes[i]||0)>.14?pad.axes[i]:0;
   const steer=held('KeyD','ArrowRight')-held('KeyA','ArrowLeft')+axis(0);
   const brake=keys.has('Space')||padButtons[1]?1:0,reel=keys.has('KeyQ')||padButtons[5]?1:keys.has('KeyZ')||padButtons[4]?-1:0;
   if(axis(2))orbit+=delta*axis(2)*2.1;
   else if(!camera)orbit*=Math.exp(-delta*4.8);
   time+=delta;acc+=delta*120;const steps=Math.floor(acc);acc-=steps;
   e.step(gas,steer,brake,reel,steps);e.status();
   if(!drill&&(v[28]||v[24]-lastSave>25)){if(!save()){e.ack();lastSave=v[24]}}
   engineSound(gas);
   if(v[12]!==0 || gas!==0 || camera || axis(2) || Math.abs(v[6])>.02)intro=Math.max(0,intro-delta*1.35);
   const blend=intro*intro*(3-2*intro);
   draw(v,orbit-blend*.55,distance-blend*.9,1.34+distance*.245-blend*1.52,time,beams);
   if(now-lastPaint>50){hud(now);lastPaint=now}
  }
  requestAnimationFrame(frame)
 }
 label();e.status();draw(v,-intro*.55,distance-intro*.9,3.4-intro*1.52,0);hud(0);$('loading').hidden=true;
 requestAnimationFrame(frame);
}
