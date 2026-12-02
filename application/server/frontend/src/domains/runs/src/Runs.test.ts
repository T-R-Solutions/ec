import { afterEach, expect, test, vi } from 'vitest'
import Runs from './Runs.vue'
import type { Run, Output } from './output'
import { all, button, deferred, event, mount, settle } from '../../../../test-support/renderer'
let cleanup:(()=>void)|undefined
afterEach(()=>{cleanup?.();cleanup=undefined;vi.useRealTimers();vi.unstubAllGlobals()})
const run:Run={runId:7,revisionId:3,configHash:'a'.repeat(64),commit:'b'.repeat(40),state:'running',cancelRequested:false,result:null,attempts:[{attemptId:9,runId:7,ordinal:1,agentId:'worker',agentSessionId:'s',fence:1,leaseUntil:'2030',state:'running',resultReceipt:null}]}
const output:Output={logs:[{sequence:1,stream:'stderr',data:'1b3c7363726970743e',receipt:{}}],upload:null,parts:[]}
function setup(api:ReturnType<typeof vi.fn>,allowed=true) { const wrapper=mount(Runs,{api,project:'ec',published:3,allowed,runId:7});cleanup=wrapper.unmount;return wrapper }
test('polling é sequencial e para na desmontagem; saída é texto e tentativa mantém proveniência',async()=>{
 vi.useFakeTimers();const wait=deferred();const api=vi.fn().mockReturnValueOnce(wait.promise).mockImplementation(async(path:string)=>path.endsWith('/output')?output:path.endsWith('/7')?run:{runs:[run]})
 const {root}=setup(api);await vi.advanceTimersByTimeAsync(8000);expect(api).toHaveBeenCalledTimes(1)
 wait.resolve({runs:[run]});await settle();expect(root.text).toContain('Revisão imutávelr3');expect(root.text).toContain('worker');expect(root.text).toContain('Etapa 1 · sequência 1 · stderr');expect(root.text).toContain('\\u001b<script>');expect(all(root,'script')).toHaveLength(0)
 expect(root.text).toContain('Nenhum artefato recebido');expect(all(root,'a').some(a=>a.text==='Baixar artefato')).toBe(false)
 await vi.advanceTimersByTimeAsync(2000);expect(api).toHaveBeenCalledTimes(6)
 const signal=api.mock.calls.at(-1)![2] as AbortSignal
 cleanup!();cleanup=undefined;expect(signal.aborted).toBe(true);await vi.advanceTimersByTimeAsync(5000);expect(api).toHaveBeenCalledTimes(6)
})
test('erro de saída distingue consulta vazia; staging, truncamento e falha de artefato têm mensagens distintas',async()=>{
 const terminal={...run,state:'failed',attempts:[{...run.attempts[0],state:'failed',resultReceipt:{exitCode:1,output:{truncated:true,artifactError:'missing_file'}}}]}
 let fail=true
 const api=vi.fn(async(path:string)=>{if(path.endsWith('/output')) {if(fail)throw new Error('offline');return {...output,logs:[],upload:{size:1,sha256:'a'.repeat(64),receipt:null},parts:[{sequence:1,data:'ff'}]}}return path.endsWith('/7')?terminal:{runs:[terminal]}})
 const {root}=setup(api,false);await settle();expect(root.text).toContain('Falha ao consultar a saída');expect(root.text).not.toContain('Nenhum log recebido');expect(root.text).toContain('Logs truncados');expect(root.text).toContain('missing_file');expect(all(root,'button').some(b=>b.text==='Executar revisão publicada')).toBe(false)
 fail=false;await event(button(root,'Atualizar execuções'),'click');expect(root.text).toContain('Nenhum log recebido');expect(root.text).toContain('Artefato em staging');expect(all(root,'a').some(a=>a.text==='Baixar artefato')).toBe(false)
})
test('download só aparece depois de verificar receipt e bytes; URL é revogada',async()=>{
 const create=vi.fn(()=> 'blob:verified'),revoke=vi.fn();vi.stubGlobal('URL',{createObjectURL:create,revokeObjectURL:revoke})
 const terminal={...run,state:'succeeded'}
 const api=vi.fn(async(path:string)=>path.endsWith('/output')?{...output,upload:{size:0,sha256:'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',receipt:{}},parts:[]}:path.endsWith('/7')?terminal:{runs:[terminal]})
 const {root}=setup(api);await vi.waitFor(()=>expect(create).toHaveBeenCalledTimes(1));await settle()
 expect(create).toHaveBeenCalledTimes(1);expect(all(root,'a').find(a=>a.text==='Baixar artefato')?.props.href).toBe('blob:verified')
 cleanup!();cleanup=undefined;expect(revoke).toHaveBeenCalledWith('blob:verified')
})
