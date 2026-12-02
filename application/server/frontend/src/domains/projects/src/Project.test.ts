import { afterEach, expect, test, vi } from 'vitest'
import { reactive } from 'vue'
import Project from './Project.vue'
import { ApiError } from '../../../shared/api'
import { all, button, deferred, event, mount, settle } from '../../../../test-support/renderer'
let cleanup:(()=>void)|undefined
afterEach(()=>{cleanup?.();cleanup=undefined})
test('projeto usa papel da lista e ponteiros do detalhe; foco inicial e links contextuais',async()=>{
 const api=vi.fn(async(path:string)=>path==='/projects'?{projects:[{project:'ec',role:'viewer',published:9,effective:9}]}:{project:'ec',published:3,effective:2})
 const wrapper=mount(Project,{api,project:'ec',section:'project'});cleanup=wrapper.unmount;await settle()
 expect(wrapper.root.text).toContain('Publicada: r3 · Efetiva: r2');expect(wrapper.root.text).toContain('viewer');expect(wrapper.root.text).toContain('A revisão publicada difere')
 expect(all(wrapper.root,'h1')[0].focused).toBe(true)
 expect(all(wrapper.root,'a').map(a=>a.props.href)).toEqual(['#/','#/projects/ec','#/projects/ec/configuration','#/projects/ec/runs'])
 expect(wrapper.root.text).not.toContain('Você pode publicar')
})
test('404 é genérico e tentativa seguinte não revela nome/conteúdo protegido',async()=>{
 const api=vi.fn().mockRejectedValue(new ApiError(404,'project'))
 const wrapper=mount(Project,{api,project:'privado',section:'project'});cleanup=wrapper.unmount;await settle()
 expect(wrapper.root.text).toContain('Projeto indisponível ou sem acesso');expect(wrapper.root.text).not.toContain('privado');expect(all(wrapper.root,'nav')).toHaveLength(1)
 api.mockImplementation(async(path:string)=>path==='/projects'?{projects:[{project:'privado',role:'admin'}]}:{project:'privado',published:0,effective:0})
 await event(button(wrapper.root,'Tentar novamente'),'click');expect(wrapper.root.text).toContain('ainda não tem uma configuração publicada')
})
test('trocar projeto aborta consulta e resposta antiga não substitui contexto atual',async()=>{
 const old=deferred();const api=vi.fn((path:string,_body?:unknown,_signal?:AbortSignal)=>path==='/projects'?Promise.resolve({projects:[{project:'alpha',role:'admin'},{project:'beta',role:'viewer'}]}):path.endsWith('alpha')?old.promise:Promise.resolve({project:'beta',published:1,effective:1}))
 const props=reactive({api,project:'alpha',section:'project'})
 const wrapper=mount(Project,props);cleanup=wrapper.unmount;await settle();const signal=api.mock.calls[0][2] as AbortSignal
 props.project='beta';await settle();expect(signal.aborted).toBe(true);expect(wrapper.root.text).toContain('beta');expect(wrapper.root.text).not.toContain('alpha')
 old.resolve({project:'alpha',published:33,effective:33});await settle();expect(wrapper.root.text).not.toContain('r33');expect(wrapper.root.text).toContain('Publicada: r1')
})
