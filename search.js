const categories=[...new Set(items.map(x=>x.category))].sort()
const topics=[...new Set(policies.map(x=>x.citation.split(' ·')[0]))]
const hints={
 I1:'stock status availability inventory backorder discontinued', I2:'shortage insufficient partial stock shortfall',
 I3:'replenish restock dates replenishment',N1:'negotiation negotiate supplier review',N2:'contact email draft inquiry',
 O1:'ordering minimum order moq quantity', O2:'convert pieces packs round',O3:'estimate quote includes',
 P1:'pricing price bulk tier volume discount',P2:'standard discounts category thresholds',P3:'exceptions double',
 P4:'conflicting unverifiable missing prices',R1:'returns return window deadline eligibility refund unopened',
 R2:'damaged damage broken report defective',S1:'transit delivery arrival dispatch time long arrive',
 S2:'shipping free freight cost charges fees expedited domestic split',A1:'substitution substitute alternative replacement',
 A2:'compare total cost alternatives',A3:'budget multi item purchase plan'}
function chunks(text,mode){
 if(mode==='Semantic')return [text]
 const words=text.split(' '), out=[]
 if(mode==='Fixed'){
  for(let i=0;i<words.length;i+=36){
   out.push(words.slice(i,i+44).join(' '))
   if(i+44>=words.length)break
  }
 }else{
  let group=''
  for(const sentence of text.split(/(?<=[.?!])\s+/)){
   if(group && (group+' '+sentence).split(' ').length>55){out.push(group);group=''}
   group=(group+' '+sentence).trim()
  }
  if(group)out.push(group)
 }
 return out
}
const stop=new Set('a an and are can could do does for from get give have how i in is it me my of on or our please show tell the there to us we what when where which will with would you your policy policies about if this that'.split(' '))
const tokens=s=>[...new Set((s.toLowerCase().match(/[a-z0-9]+/g)||[]).filter(w=>!stop.has(w)).map(w=>w.replace(/ies$/,'y').replace(/(.{3})s$/,'$1')))]
function lookup(q,mode){
 const query=tokens(q)
 const scores=policies.flatMap(p=>{
  const title=tokens(hints[p.doc_id]+' '+p.citation.split(' · ')[1])
  return chunks(p.excerpt,mode).map((part,index)=>{
   const body=tokens(part)
   const score=query.reduce((sum,w)=>sum+(title.includes(w)?4:0)+(body.includes(w)?1:0),0)
   return {p,part,index,score}
  })
 }).sort((a,b)=>b.score-a.score||a.index-b.index)
 return scores[0]?.score>=4?scores[0]:null
}
function search(question,mode){
 const q=question.toLowerCase().trim()
 const codes=[...q.matchAll(/\bsq[- ]?(\d+)\b/g)].map(m=>'SQ-'+m[1].padStart(4,'0'))
 if(codes.length){
  const rows=items.filter(r=>codes.includes(r.sku))
  return {rows,missing:codes.filter(c=>!rows.some(r=>r.sku===c))}
 }
 const cat=categories.find(c=>new RegExp('\\b'+c+'\\b','i').test(q))
 const inventory=/\b(products?|items?|suppl(?:y|ies)|sku[s]?|category|list|catalog|stock|available|inventory|cheapest|expensive|brands?)\b/.test(q)
 const query=tokens(q).filter(w=>!['product','item','supply','sku','category','list','catalog','stock','out','low','available','inventory','cheapest','expensive','brand','many','much','cost','price','quantity','unit','all','find','any','carry','sell','more','most','least','some','option','under','minimum','order','show','discontinued'].includes(w))
 const policy=lookup(q,mode)
 if(cat && q===cat.toLowerCase()) return {rows:items.filter(r=>r.category===cat)}
 if(!cat&&!query.length&&!inventory)return {policy}
 if(/\bpolic(y|ies)\b/.test(q))return {policy}
 let rows=items.filter(r=>{
  if(cat&&inventory&&r.category!==cat)return false
  const fields=tokens([r.product,r.category,r.warehouse,r.description].join(' '))
  return query.every(w=>fields.includes(w))
 })

 const state=q.match(/out of stock|low stock|in stock|discontinued/)
 if(state)rows=rows.filter(r=>r.status.toLowerCase()===state[0])
 else if(/available/.test(q))rows=rows.filter(r=>r.available_qty>0)
 if(/cheapest|most expensive/.test(q))rows.sort((a,b)=>(a.base_usd??Infinity)-(b.base_usd??Infinity))
 if(q.includes('most expensive'))rows.reverse()
 if(rows.length||cat&&inventory)return {rows}
 if(inventory&&!/shortage|low stock|out of stock|stock status/.test(q))return {}
 return {policy}
}
