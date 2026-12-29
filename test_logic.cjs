const assert = require('node:assert/strict')
const vm = require('node:vm')
const source = require('node:fs').readFileSync('web/stock.js','utf8')+'\n'+require('node:fs').readFileSync('web/index.html','utf8').split('<script>')[1].split('</script>')[0]
const storage = new Map()
function boot(){
  const fields = {}
  const sandbox = {
    localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},
    document:{getElementById:id=>fields[id]??={showModal(){},close(){},value:''}}
  }
  vm.createContext(sandbox)
  vm.runInContext(source,sandbox)
  return code=>vm.runInContext(code,sandbox)
}
let run=boot()
assert.equal(run('data[0].shops.length'),3)
assert.equal(run('data[1].shops.length'),8)
assert.equal(run('generate("Edgewood",1).shops.length'),6)
const confirm='$("form").onsubmit({preventDefault(){}})'
run('trade(); $("qty").value=1;$("item").value="Jade idol";$("value").value=300')
run(confirm)
assert.match(run('$("error").textContent'),/cannot afford/)
run('$("value").value=40')
run(confirm)
run=boot()
assert.equal(run('data[0].shops[0].cash'),8000)
assert.equal(run('data[0].shops[0].stock.at(-1).item'),'Jade idol')
run('trade(data[0].shops[0].stock.length-1);$("qty").value=1;$("agreed").value=36')
run(confirm)
assert.equal(run('data[0].shops[0].stock.at(-1).qty'),0)
assert.equal(run('data[0].shops[0].cash'),11600)
assert.equal(run('data[0].shops[0].log.length'),2)
console.log('Trade and settlement logic passed')
for(const year of ['2014','2024']){
 for(const tier of [0,1,2]){
  for(let n=0;n<25;n++){
   const place=run('generate("Test",'+tier+',"'+year+'",'+(n%2===1)+')')
   const arcane=place.shops.filter(s=>s.i===2)
   assert.equal(arcane.length,tier)
   for(const shop of place.shops){
    assert(shop.stock.length)
    assert.equal(new Set(shop.stock.map(g=>g.id)).size,shop.stock.length)
    for(const g of shop.stock){
     assert(g.qty>0 && g.cost>0 && g.shops.includes(run('kinds['+shop.i+']')))
     if(g.rank===4) assert(tier===2 && n%2===1 && shop.i===2)
     if(tier===1) assert((g.rank??0)<=2)
    }
   }
   for(const shop of arcane){
    assert(shop.stock.some(g=>g.id==='potion_of_healing'))
    assert(shop.stock.some(g=>g.kind==='scroll' && g.level>=0))
    assert(shop.stock.some(g=>g.kind==='weapon' && g.rank===tier+1))
    assert.equal(shop.stock.filter(g=>g.rank===4).length,Number(tier===2 && n%2===1))
   }
  }
 }
}
console.log('150 settlements passed')
