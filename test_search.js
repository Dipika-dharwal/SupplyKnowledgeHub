const assert=require('node:assert/strict')
const script=require('fs').readFileSync(__dirname+'/index.html','utf8').split('<script>')[1].split('</script>')[0]
new Function(script)
const {search,items,categories,policies,chunks}=new Function(script.split('const $=')[0]+';return {search,items,categories,policies,chunks}')()
for(const mode of ['Fixed','Hybrid','Semantic']){
 for(const [q,code] of Object.entries({'What qualifies for free shipping?':'S2','How do I report damaged goods?':'R2','How do bulk discounts work?':'P1','What is the return window?':'R1','What is the restock policy?':'I3','Minimum order quantity?':'O1'}))
  assert.equal(search(q,mode).policy?.p.doc_id,code,q)
 for(const cat of categories)assert.deepEqual(search('List '+cat+' products',mode).rows,items.filter(r=>r.category===cat))
 const availableShipping=items.filter(r=>r.category==='Shipping'&&r.available_qty>0)
 assert.equal(availableShipping.length,75)
 for(const q of ['available Shipping supplies','Which shipping supplies are available?'])
  assert.deepEqual(search(q,mode).rows,availableShipping)
 assert.equal(search('Stock for SQ-0001?',mode).rows[0].available_qty,2673)
 assert.equal(search('SQ-9999',mode).rows.length,0)
 assert.equal(search('What is the weather?',mode).policy,null)
 assert.ok(search('Price of blue pens?',mode).rows.length)
 console.log(mode,policies.flatMap(p=>chunks(p.excerpt,mode)).length,'passages')
}
