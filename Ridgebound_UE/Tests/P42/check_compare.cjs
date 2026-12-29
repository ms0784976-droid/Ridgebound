const fs=require("node:fs"), path=require("node:path"), assert=require("node:assert/strict");
const dir=path.resolve(__dirname,"../../Evidence/P42");
const html=fs.readFileSync(path.join(dir,"Compare.html"),"utf8");
const buttons=[], nodes={};
const document={
 querySelectorAll:()=>buttons,
 querySelector:k=>k==="button"?buttons[0]:nodes[k]??={style:{},appendChild:b=>buttons.push(b)},
 createElement:()=>({setAttribute(k,v){this[k]=v},click(){this.onclick()}})
};
require("node:vm").runInNewContext(html.split("<script>")[1].split("</script>")[0],{document});
assert.equal(buttons.length,10);
const files=new Set();
for(const button of buttons){
 button.click();
 assert.equal(button["aria-pressed"],true);
 for(const k of ["#final","#prior"]){
  if(nodes[k].hidden)continue;
  files.add(nodes[k].src);
  assert.ok(fs.statSync(path.join(dir,nodes[k].src)).size>0);
 }
}
assert.equal(files.size,18);
nodes.input.value=72;
nodes.input.oninput();
assert.equal(nodes.i.style.left,"72%");
console.log("10 views, 18 files, slider OK");
