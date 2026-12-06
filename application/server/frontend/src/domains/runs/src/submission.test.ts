import { beforeEach, expect, test, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { useSubmissions, matchesSubmission, type SubmissionRequest } from './submission'
import { ApiError } from '../../../shared/api'
import { deferred } from '../../../../test-support/renderer'
beforeEach(() => setActivePinia(createPinia()))
const receipt=(request:SubmissionRequest)=>({...request,runId:7,configHash:'a'.repeat(64),commit:'b'.repeat(40)})
test('revisão publicada positiva e operator são necessários; receipt vincula execução à revisão congelada',async()=>{
 const store=useSubmissions(),api=vi.fn();await store.submit(api,'ec',0,true);await store.submit(api,'ec',3,false);expect(api).not.toHaveBeenCalled()
 const wait=deferred();api.mockReturnValue(wait.promise);const operation=store.submit(api,'ec',3,true)
 const d=store.open('ec'),sent=d.pending!;expect(Object.isFrozen(sent)).toBe(true);expect(sent.revisionId).toBe(3)
 await store.submit(api,'ec',4,true);expect(api).toHaveBeenCalledTimes(1)
 wait.resolve(receipt(sent));expect(await operation).toEqual(receipt(sent));expect(d.pending).toBeUndefined();expect(d.receipt?.revisionId).toBe(3)
 expect(api).toHaveBeenCalledWith('/projects/ec/runs',sent)
})
test('timeout e receipt404 permitem replay do mesmo ID/revisão; consulta posterior confirma sem novo run',async()=>{
 const store=useSubmissions(),d=store.open('ec'),api=vi.fn().mockRejectedValueOnce(new Error('network')).mockRejectedValueOnce(new ApiError(404,'receipt'))
 await store.submit(api,'ec',3,true);const sent=d.pending!
 expect(d.message).toContain('Confirmação de execução pendente')
 await store.submit(api,'ec',4,true,'receipt');expect(d.pending).toBe(sent)
 api.mockResolvedValue(receipt(sent));await store.submit(api,'ec',4,true,'replay')
 expect(api.mock.calls[1]).toEqual(['/projects/ec/run-receipts/'+sent.requestId]);expect(api.mock.calls[2]).toEqual(['/projects/ec/runs',sent]);expect(d.receipt?.revisionId).toBe(3)
})
test('recuperação por recibo não aceita revisão, ID ou proveniência divergentes',async()=>{
 const store=useSubmissions(),d=store.open('ec'),api=vi.fn().mockRejectedValueOnce(new Error('lost'))
 await store.submit(api,'ec',3,true);const sent=d.pending!
 const ok=receipt(sent)
 for(const value of [{...ok,requestId:'other'},{...ok,revisionId:4},{...ok,runId:0},{...ok,configHash:'x'},{...ok,commit:'x'}])expect(matchesSubmission(value,sent)).toBe(false)
 api.mockResolvedValue({...ok,revisionId:4});await store.submit(api,'ec',3,true,'receipt');expect(d.pending).toBe(sent);expect(d.receipt).toBeUndefined()
 api.mockResolvedValue(ok);expect(await store.submit(api,'ec',9,true,'receipt')).toEqual(ok)
})
test('resposta depois da limpeza de sessão não restaura recibo nem pedido',async()=>{
 const store=useSubmissions(),wait=deferred(),api=vi.fn().mockReturnValue(wait.promise)
 const post=store.submit(api,'ec',3,true);const sent=store.open('ec').pending!;store.clear();wait.resolve(receipt(sent));expect(await post).toBeUndefined();expect(store.open('ec').receipt).toBeUndefined();expect(store.open('ec').pending).toBeUndefined()
})
test('recibos JSON exigem hashes string ASCII minúsculos de comprimento exato',async()=>{
 const store=useSubmissions(),d=store.open('ec'),api=vi.fn().mockRejectedValueOnce(new Error('lost'))
 await store.submit(api,'ec',3,true);const sent=d.pending!,ok=receipt(sent)
 for(const field of ['configHash','commit'] as const){
  const valid=ok[field]
  for(const invalid of [[valid],null,123,{},valid.slice(1),valid+'a',valid.toUpperCase(),'g'+valid.slice(1),valid.slice(1)+'\n','é'+valid.slice(1)]){
   api.mockResolvedValue(JSON.parse(JSON.stringify({...ok,[field]:invalid})))
   expect(await store.submit(api,'ec',3,true,'receipt')).toBeUndefined()
   expect(d.pending).toBe(sent);expect(d.receipt).toBeUndefined()
  }
 }
 expect(matchesSubmission({...ok,configHash:'0123456789abcdef'.repeat(4),commit:'0123456789abcdef'.repeat(2)+'01234567'},sent)).toBe(true)
 api.mockResolvedValue(ok);expect(await store.submit(api,'ec',3,true,'receipt')).toEqual(ok)
})
