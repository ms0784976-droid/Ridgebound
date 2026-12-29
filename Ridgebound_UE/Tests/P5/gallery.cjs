const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const out=path.resolve(__dirname,'../../Evidence/P5')
const buttons=[],elements={nav:{appendChild:b=>buttons.push(b)}}
const document={querySelector:k=>elements[k]??={},querySelectorAll:()=>buttons,
  createElement:()=>({setAttribute(k,v){this[k]=v}})}
require('node:vm').runInNewContext(fs.readFileSync(path.join(out,'Review.html'),'utf8').split('<script>')[1].split('</script>')[0],{document})
const images=new Set()
assert.equal(buttons.length,3)
for(const b of buttons){
 b.onclick()
 assert.equal(b['aria-pressed'],true)
 for(let i=0;i<13;i++){
  assert.equal(elements.input.value,i)
  const src=elements.img.src
  assert.equal(src,elements['#full'].href)
  assert(fs.statSync(path.join(out,src)).size>0)
  images.add(src)
  elements['#next'].onclick()
 }
}
assert.equal(images.size,39)
elements['#prev'].onclick()
assert.equal(elements.input.value,12)
elements.input.oninput({target:{value:'10'}})
assert.match(elements.img.src,/Resumed/)
console.log('3 contracts / 39 frames / slider and controls OK')
