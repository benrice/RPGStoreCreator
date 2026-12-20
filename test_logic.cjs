const assert = require('node:assert/strict')
const vm = require('node:vm')
const source = require('node:fs').readFileSync('web/index.html','utf8').split('<script>')[1].split('</script>')[0]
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
assert.equal(run('data[0].shops.length'),2)
assert.equal(run('data[1].shops.length'),6)
assert.equal(run('generate("Edgewood",1).shops.length'),4)
const confirm='$("form").onsubmit({preventDefault(){}})'
run('data[0].shops[0].dc=14; trade(); $("qty").value=1;$("item").value="Jade idol";$("value").value=300')
run(confirm)
assert.match(run('$("error").textContent'),/cannot afford/)
run('$("value").value=40')
run(confirm)
run=boot()
assert.equal(run('data[0].shops[0].cash'),8000)
assert.equal(run('data[0].shops[0].stock.at(-1).item'),'Jade idol')
run('trade(data[0].shops[0].stock.length-1);$("qty").value=1;$("roll").value=14')
run(confirm)
assert.equal(run('data[0].shops[0].stock.at(-1).qty'),0)
assert.equal(run('data[0].shops[0].cash'),11600)
assert.equal(run('data[0].shops[0].log.length'),2)
console.log('Trade and settlement logic passed')
