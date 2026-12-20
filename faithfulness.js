// Verify the rendered answer independently of the search ranking.
function checkAnswer(panel) {
 const checks=[]
 const check=(actual,expected)=>checks.push(actual===expected)
 const text=(el,selector)=>el.querySelector(selector)?.textContent
 const quote=panel.querySelector('[data-quote]')
 if(quote){
  const doc=policies.find(p=>p.doc_id===quote.dataset.quote)
  const normalize=s=>s.replace(/\s+/g,' ').trim()
  const original=normalize(doc?.excerpt||'')
  const passage=normalize(quote.textContent)
  for(const sentence of passage.split(/(?<=[.!?])\s+/)){
   checks.push(Boolean(sentence && doc && text(panel,'h3')===doc.citation && original.includes(sentence)))
  }
  return {checks,unit:'passage segments'}
 }
 for(const el of panel.querySelectorAll('[data-record]')){
  const r=items.find(row=>String(row.row)===el.dataset.record)
  if(!r){checks.push(false);continue}
  const usd=r.base_usd==null?'Unlisted':'$'+Number(r.base_usd).toFixed(2)
  if(el.matches('button')){
   check(el.querySelector('.product').firstChild?.textContent,r.product)
   check(text(el,'small'),r.sku+' · '+r.status+' · '+(r.available_qty??'—')+' available')
   check(text(el,'.amount'),usd)
  }else{
   check(text(el,'h3'),r.product)
   check(text(el,'.muted'),r.sku+' · '+r.status+' · Workbook snapshot')
   const fields={'Available quantity':r.available_qty==null?null:new Intl.NumberFormat('en-US').format(r.available_qty),'Sale unit':r.sale_unit,'Base price':usd,'Minimum order':r.moq,'Warehouse':r.warehouse,'Transit (business days)':r.transit_business_days,'Restock date':r.restock_date?.substring(0,10),'Category':r.category,'Brand':r.brand}
   for(const cell of el.querySelectorAll('.facts div')){
    const key=text(cell,'small')
    checks.push(Object.hasOwn(fields,key)&&text(cell,'b')===String(fields[key]??'Unlisted'))
   }
  }
 }
 return {checks,unit:'inventory checks'}
}
function scoreBar(panel){
 const {checks,unit}=checkAnswer(panel)
 const total=checks.length, supported=checks.filter(Boolean).length
 const score=total?Math.floor(100*supported/total):null
 const explanation=total?
  `${supported} of ${total} ${unit} matched. We compare displayed inventory values with workbook rows or check quoted text against its PDF section. Direct excerpts often score 100%. This measures source agreement only. It cannot tell whether the answer is relevant or complete.`:
  'There is no matching answer to check against the documents.'
 return `<details class="faith"><summary><span>Faithfulness score</span><strong>${score===null?'N/A':score+'%'}</strong>${total?'<span class="meter"><span style="width:'+score+'%"></span></span>':''}<span class="why">How it works ⌄</span></summary><p>${explanation}</p></details>`
}
