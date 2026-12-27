'use strict';
// Optional bridge on the dedicated menu entry. Never changes the original files,
// roster, save identifiers or preview route in Ridgebound_Final.
(() => {
 const open=()=>!ui.modal&&ui.page==='preview'&&!ui.hidden&&!inRoom()&&trip.missionId==='pine-supply'
     &&trip.convoy[0]==='summit'&&trip.convoy.filter(Boolean).length===1;
 const drive=document.createElement('button');
 drive.style.cssText='position:fixed;bottom:18%;left:50%;transform:translateX(-50%);z-index:900;pointer-events:auto;color:#122018;background:#ffab47;padding:12px 30px;font:700 max(14px,1.08vw) system-ui;cursor:pointer;box-shadow:0 5px 25px #0006';
 drive.hidden=true;document.body.append(drive);
 function sync(){
  drive.hidden=!open();
  if(!drive.hidden)drive.textContent=t('J   /   ASTERION S5 TEST   ·   1.2 km','J   /   تجربة Asterion S5   ·   1.2 كم');
 }
 drive.onclick=()=>{if(open())location.assign(new URL('index.html?lang='+(arabic()?'ar':'en'),location.href).href)};
 new MutationObserver(sync).observe(document.querySelector('#stage'),{childList:true,subtree:true});
 window.addEventListener('keydown',event=>{
  if(event.code==='KeyJ'&&open()){event.preventDefault();drive.click()}
 },true);
 sync();
})();
