// Offline smoke test of the comparison controls and image paths.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const dir = process.argv[2] || path.resolve(__dirname, '../../Evidence/G31');
const html = fs.readFileSync(path.join(dir,'Compare.html'), 'utf8');
const buttons = [...html.matchAll(/<button data-(\w+)="(\w+)"/g)].map(([,key,value])=>({
  dataset:{[key]:value}, setAttribute(name,v){this[name]=v}
}));
assert.equal(buttons.length,8);
const elements = {};
const document = {
  querySelectorAll:()=>buttons,
  querySelector:key=>elements[key]??={style:{}}
};
require('node:vm').runInNewContext(html.split('<script>')[1].split('</script>')[0],{document});
function click(key,value){
  const button=buttons.find(b=>b.dataset[key]===value);
  assert.ok(!button.hidden);
  button.onclick();
  assert.ok(button['aria-pressed']);
}
for(const map of ['B','W']){
  click('map',map);
  for(const run of map==='B'?['Fast','High60','Scale','Native']:['Native']){
    click('run',run);
    for(const view of ['Road','Ford']){
      click('view',view);
      for (const [id,variant] of [['#old','Reference'],['#new',run]]){
        const file=elements[id].src;
        assert.equal(file,map+variant+'/'+view+'.png');
        assert.ok(fs.existsSync(path.join(dir,file)),file);
      }
    }
  }
}
elements.input.value=72;
elements.input.oninput();
assert.equal(elements.i.style.left,'72%');
console.log('PASS comparison controls and files');
