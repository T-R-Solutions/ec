import { test, expect } from 'vitest'
import { seed, serialize, fields, type Model } from './model'
test('serialização explícita inclui todos os nove campos sem coerção',()=>{
 const lines=seed('ec').trim().split('\n');expect(lines.length).toBe(9)
 const m=Object.fromEntries(lines.map(line=>{const at=line.indexOf(': ');return [JSON.parse(line.slice(0,at)),JSON.parse(line.slice(at+2))]})) as Model
 expect(Object.keys(m)).toEqual([...fields]);expect(m.timeoutSeconds).toBe('30')
 m.script='printf "não"\n\t# & *';expect(serialize(m)).toContain(JSON.stringify(m.script))
})
test('serialização protege C0/C1, BOM e separadores sem converter strings ou emoji',()=>{
 const script='\r\n\t\u0000\u001f\u007f\u0085\u009f\ufeff\u2028\u2029😀'
 const m={apiVersion:'ec/v1alpha1',kind:'ProjectPipeline',project:'ec',pipeline:'b',repository:'/r',commit:'a'.repeat(40),script,timeoutSeconds:'0030',artifact:'out'}
 const serialized=serialize(m)
 expect(serialized).not.toMatch(/[\u007f-\u009f\ufeff\u2028\u2029]/)
 const projection=Object.fromEntries(serialized.trim().split('\n').map(line=>{const at=line.indexOf(': ');return [JSON.parse(line.slice(0,at)),JSON.parse(line.slice(at+2))]}))
 expect(projection).toEqual(m)
})
