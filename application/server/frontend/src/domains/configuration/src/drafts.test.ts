import { beforeEach, test, expect, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { effectScope, watch, nextTick, toRefs } from 'vue'
import { useDrafts } from './drafts'
import { ApiError } from '../../../shared/api'
import { deferred } from '../../../../test-support/renderer'
import { yamlHash } from './publication'
beforeEach(() => setActivePinia(createPinia()))
const original = '# comentário\r\nproject: ec\r\nscript: "printf ok"\r\n'
async function ready() {
 const store = useDrafts(); const api=vi.fn().mockResolvedValue({revision:3,yaml:original,sha256:await yamlHash(original)})
 await store.initialize(api,'ec',3); return {store,d:store.open('ec'),api}
}
test('rascunho carrega string original com comentários e CRLF, reativo por projeto; primeiro rascunho é vazio',async()=>{
 const {store,d,api}=await ready();const {yaml}=toRefs(d)
 expect(d.yaml).toBe(original);expect(d.baseline).toBe(original);expect(d.base).toBe(3)
 expect(store.open('new').yaml).toBe('');expect(store.open('__proto__').yaml).toBe('')
 let observed='';const stop=watch(yaml,v=>observed=v)
 yaml.value='invalid: [';await nextTick();expect(observed).toBe('invalid: [')
 await store.initialize(api,'ec',9);expect(store.open('ec').yaml).toBe('invalid: [')
 store.clear();expect(store.open('ec').yaml).toBe('');stop()
})
test('validar envia exatamente os bytes originais; edição invalida evidência e resposta antiga não valida o novo texto',async()=>{
 const {store,d}=await ready(); const pending=deferred();const api=vi.fn().mockReturnValue(pending.promise)
 const operation=store.validate(api,'ec')
 expect(api).toHaveBeenCalledWith('/projects/ec/validation',{yaml:original})
 d.yaml='novo';pending.resolve({valid:true});await operation;expect(store.isValid(d)).toBe(false)
 api.mockResolvedValue({valid:false,diagnostic:{code:'schema',message:'Campo ausente',field:'commit'}})
 await store.validate(api,'ec');expect(d.validation?.value.diagnostic?.field).toBe('commit');expect(store.isValid(d)).toBe(false)
 api.mockResolvedValue({valid:true});await store.validate(api,'ec');expect(store.isValid(d)).toBe(true)
 d.yaml='outro';expect(store.isValid(d)).toBe(false)
})
test('sessão limpa carga, validação e publicação pendentes sem ressuscitar dados privados',async()=>{
 const {store,d}=await ready();const loading=deferred();const validation=deferred();const publishing=deferred()
 const init=store.initialize(vi.fn().mockReturnValue(loading.promise),'other',1)
 const check=store.validate(vi.fn().mockReturnValue(validation.promise),'ec')
 d.validation={yaml:d.yaml,base:d.base,value:{valid:true}}
 const post=store.publish(vi.fn().mockReturnValue(publishing.promise),'ec',true)
 const request=d.pending!;store.clear()
 loading.resolve({revision:1,yaml:'privado',sha256:''});validation.resolve({valid:true})
 publishing.resolve({requestId:request.requestId,revision:4,baseRevision:3,sha256:await yamlHash(original)})
 await Promise.all([init,check,post]);expect(store.open('ec').yaml).toBe('');expect(store.open('other').yaml).toBe('');expect(store.open('ec').receipt).toBeUndefined()
})
test('publicação conserva snapshot e valida recibo; edições posteriores não são sobrescritas',async()=>{
 const {store,d}=await ready();d.validation={yaml:d.yaml,base:d.base,value:{valid:true}}
 const pending=deferred();const api=vi.fn().mockReturnValue(pending.promise)
 const post=store.publish(api,'ec',true);const sent=d.pending!
 expect(Object.isFrozen(sent)).toBe(true);expect(sent).toEqual({requestId:expect.any(String),baseRevision:3,yaml:original})
 d.yaml='edição posterior';pending.resolve({requestId:sent.requestId,revision:4,baseRevision:3,sha256:await yamlHash(original)})
 expect(await post).toBe(true);expect(d.yaml).toBe('edição posterior');expect(d.base).toBe(4);expect(d.baseline).toBe(original);expect(d.pending).toBeUndefined();expect(store.isValid(d)).toBe(false)
})
test('resposta perdida consulta recibo, 404 conserva pedido e replay reutiliza ID, base e bytes',async()=>{
 const {store,d}=await ready();d.validation={yaml:d.yaml,base:d.base,value:{valid:true}}
 const api=vi.fn().mockRejectedValueOnce(new Error('lost')).mockRejectedValueOnce(new ApiError(404,'receipt'))
 await store.publish(api,'ec',true);const sent=d.pending!;d.yaml='outro texto'
 expect(d.message).toContain('Confirmação de publicação pendente')
 await store.publish(api,'ec',true,'receipt');expect(d.pending).toBe(sent);expect(d.message).toContain('Recibo ainda não encontrado')
 api.mockResolvedValue({requestId:sent.requestId,revision:4,baseRevision:3,sha256:await yamlHash(original)})
 await store.publish(api,'ec',true,'replay')
 expect(api.mock.calls[0]).toEqual(['/projects/ec/publications',sent]);expect(api.mock.calls[1]).toEqual(['/projects/ec/receipts/'+sent.requestId]);expect(api.mock.calls[2]).toEqual(['/projects/ec/publications',sent]);expect(d.yaml).toBe('outro texto');expect(d.receipt?.revision).toBe(4)
})
test('409 preserva texto/base; comparação exige escolha explícita e revalidação antes de novo pedido',async()=>{
 const {store,d}=await ready();d.validation={yaml:d.yaml,base:d.base,value:{valid:true}}
 const api=vi.fn().mockRejectedValue(new ApiError(409,'base_conflict'))
 await store.publish(api,'ec',true);expect(d.conflict).toBe(true);expect(d.yaml).toBe(original);expect(d.base).toBe(3)
 const reads=vi.fn().mockResolvedValueOnce({published:5}).mockResolvedValueOnce({revision:5,yaml:'remoto',sha256:'a'})
 await store.compare(reads,'ec');expect(d.base).toBe(3);expect(d.remote?.yaml).toBe('remoto')
 store.resolve('ec');expect(d.base).toBe(5);expect(d.baseline).toBe('remoto');expect(d.yaml).toBe(original);expect(d.pending).toBeUndefined();expect(store.isValid(d)).toBe(false)
 await store.publish(api,'ec',true);expect(api).toHaveBeenCalledTimes(1)
})
test('viewer não envia e recibo incompatível não confirma publicação',async()=>{
 const {store,d}=await ready();d.validation={yaml:d.yaml,base:d.base,value:{valid:true}}
 const api=vi.fn().mockResolvedValue({requestId:'errado',revision:4,baseRevision:3,sha256:'a'.repeat(64)})
 await store.publish(api,'ec',false);expect(api).not.toHaveBeenCalled()
 await store.publish(api,'ec',true);expect(d.pending).toBeDefined();expect(d.receipt).toBeUndefined();expect(d.message).toContain('Confirmação de publicação pendente')
})
test('recibo recuperado confirma publicação sem repetir o POST',async()=>{
 const {store,d}=await ready();d.validation={yaml:d.yaml,base:d.base,value:{valid:true}}
 const api=vi.fn().mockRejectedValueOnce(new SyntaxError('lost response'))
 await store.publish(api,'ec',true);const sent=d.pending!
 api.mockResolvedValue({requestId:sent.requestId,revision:4,baseRevision:3,sha256:await yamlHash(sent.yaml)})
 expect(await store.publish(api,'ec',true,'receipt')).toBe(true)
 expect(api.mock.calls[1]).toEqual(['/projects/ec/receipts/'+sent.requestId]);expect(d.pending).toBeUndefined()
})
test('guardas do rascunho sobrevivem à saída/reabertura da rota e recusam validação ABA',async()=>{
 const store=useDrafts(), route=effectScope()
 const d=route.run(()=>store.open('ec'))!
 await store.initialize(vi.fn().mockResolvedValue({revision:3,yaml:original,sha256:''}),'ec',3)
 route.stop();expect(store.open('ec')).toBe(d)
 const old=deferred(), api=vi.fn().mockReturnValueOnce(old.promise)
 const checking=store.validate(api,'ec'), version=d.version
 d.yaml='B';expect(d.yaml).toBe('B');expect(d.version).toBeGreaterThan(version);expect(d.validating).toBe(false);d.yaml=original
 expect(d.version).toBeGreaterThan(version);expect(d.validating).toBe(false)
 api.mockResolvedValueOnce({valid:false,diagnostic:{code:'current',message:'atual'}})
 await store.validate(api,'ec');old.resolve({valid:true});await checking
 expect(store.isValid(d)).toBe(false);expect(d.validation?.value.diagnostic?.code).toBe('current')
})
test('store é dono das guardas e encerra os watchers no dispose',async()=>{
 const {store,d}=await ready(), version=d.version
 store.$dispose();d.yaml='após dispose';expect(d.version).toBe(version)
})
