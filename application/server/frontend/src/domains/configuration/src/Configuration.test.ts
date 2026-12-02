import { afterEach, expect, test, vi } from 'vitest'
import Configuration from './Configuration.vue'
import { all, button, deferred, event, input, mount, settle } from '../../../../test-support/renderer'
import { serialize, type Model } from './model'
import { yamlHash } from './publication'
let cleanup:(()=>void)|undefined
afterEach(()=>{cleanup?.();cleanup=undefined})
function setup(api=vi.fn().mockResolvedValue({revision:2,yaml:'# comentário\r\nproject: ec\r\n',sha256:'a'.repeat(64)}),allowed=true) {
 const wrapper=mount(Configuration,{api,project:'ec',published:2,effective:1,allowed,refresh:vi.fn()});cleanup=wrapper.unmount;return {...wrapper,api}
}
test('editor preserva original, valida bytes e associa diagnóstico de linha/campo ao texto atual',async()=>{
 const {root,api}=setup();await settle();const text=all(root,'textarea')[0]
 expect(text.value).toBe('# comentário\r\nproject: ec\r\n');expect(root.text).toContain('Schema ec/v1')
 const pending=deferred();api.mockReturnValueOnce(pending.promise)
 const checking=event(button(root,'Validar YAML'),'click');await settle()
 expect(api.mock.calls.at(-1)).toEqual(['/projects/ec/validation',{yaml:'# comentário\r\nproject: ec\r\n'}])
 await input(text,'inválido');pending.resolve({valid:false,diagnostic:{code:'old',message:'antigo'}});await checking
 expect(root.text).not.toContain('antigo');expect(root.text).toContain('Rascunho não validado')
 api.mockResolvedValueOnce({valid:false,diagnostic:{code:'yaml',message:'Esperado valor',line:1,column:3,field:'script'}})
 await event(button(root,'Validar YAML'),'click');expect(root.text).toContain('YAML inválido: Esperado valor');expect(root.text).toContain('linha 1');expect(root.text).toContain('coluna 3');expect(text.props['aria-invalid']).toBe('true')
 api.mockResolvedValueOnce({valid:true,projection:{project:'ec'}});await event(button(root,'Validar YAML'),'click');expect(root.text).toContain('YAML válido para este rascunho');expect(button(root,'Publicar configuração').props.disabled).toBe(false)
 await input(text,'novo');expect(button(root,'Publicar configuração').props.disabled).toBe(true)
})
test('viewer não recebe ação publicar; histórico, comparação e sugestões não substituem automaticamente rascunho',async()=>{
 const {root,api}=setup(undefined,false);await settle();expect(all(root,'button').some(b=>b.text==='Publicar configuração')).toBe(false)
 expect(root.text).toContain('Texto com realce');expect(root.text).toContain('Comparação com a base');expect(root.text).toContain('Histórico de revisões')
 await input(all(root,'select')[0],'commit');await event(button(root,'Inserir campo'),'click');expect(all(root,'textarea')[0].value).toBe('# comentário\r\nproject: ec\r\ncommit: ""\n')
 api.mockResolvedValueOnce({revision:1,yaml:'original histórico',sha256:'b'.repeat(64)})
 await event(button(root,'Consultar revisão'),'click');expect(root.text).toContain('original histórico');expect(all(root,'textarea')[0].value).toContain('commit: ""')
})
const projected:Model={apiVersion:'ec/v1alpha1',kind:'ProjectPipeline',project:'ec',pipeline:'build',repository:'/local/repo',commit:'a'.repeat(40),script:'printf "ação"\r\n\t\u0085\ufeff😀',timeoutSeconds:'0030',artifact:'out.txt'}
const commented='# comentário original\r\n'+serialize(projected).replaceAll('\n','\r\n')
test('controles alternam sem mudar bytes e revisam, cancelam e aplicam explicitamente nove campos',async()=>{
 const api=vi.fn().mockResolvedValueOnce({revision:2,yaml:commented,sha256:''}).mockResolvedValueOnce({valid:true,projection:projected})
 const {root}=setup(api);await settle()
 await event(button(root,'Formulário'),'click')
 const field=(id:string)=>[...all(root,'input'),...all(root,'textarea')].find(n=>n.props.id==='pipeline-field-'+id)!
 expect(button(root,'Formulário').props['aria-pressed']).toBe(true)
 expect(field('project').props.readonly).toBe(true);expect(field('pipeline').props.readonly).toBe(false)
 expect(field('timeoutSeconds').value).toBe('0030');expect(field('script').tag).toBe('textarea')
 await event(button(root,'YAML'),'click');expect(all(root,'textarea')[0].value).toBe(commented)
 await event(button(root,'Formulário'),'click');await input(field('pipeline'),'release')
 expect(button(root,'Publicar configuração').props.disabled).toBe(true)
 api.mockResolvedValueOnce({valid:true,projection:projected});await event(button(root,'Validar YAML'),'click')
 expect(field('pipeline').value).toBe('release');expect(button(root,'Publicar configuração').props.disabled).toBe(true)
 await event(button(root,'YAML'),'click');expect(all(root,'textarea')[0].value).toBe(commented)
 await event(button(root,'Formulário'),'click');expect(field('pipeline').value).toBe('release')
 const expected={...projected,pipeline:'release'}
 api.mockResolvedValueOnce({valid:true,projection:expected});await event(button(root,'Revisar alteração do Formulário'),'click')
 const previews=all(root,'pre');expect(previews.find(n=>n.props.id==='form-original-yaml')?.text).toBe(commented)
 expect(previews.find(n=>n.props.id==='form-candidate-yaml')?.text).toBe(serialize(expected));expect(root.text).toContain('comentários');expect(root.text).toContain('CRLF')
 api.mockResolvedValueOnce({valid:true,projection:projected});await event(button(root,'Validar YAML'),'click')
 expect(all(root,'pre').find(n=>n.props.id==='form-candidate-yaml')?.text).toBe(serialize(expected))
 await event(button(root,'YAML'),'click');await event(button(root,'Formulário'),'click')
 expect(all(root,'pre').find(n=>n.props.id==='form-candidate-yaml')?.text).toBe(serialize(expected))
 await event(button(root,'Cancelar alteração'),'click');await event(button(root,'YAML'),'click');expect(all(root,'textarea')[0].value).toBe(commented)
 await event(button(root,'Formulário'),'click');await input(field('pipeline'),'release')
 api.mockResolvedValueOnce({valid:true,projection:expected});await event(button(root,'Revisar alteração do Formulário'),'click');await event(button(root,'Aplicar ao rascunho'),'click')
 expect(root.text).toContain('Alteração aplicada ao rascunho');expect(root.text).toContain('base r2')
 expect(button(root,'Publicar configuração').props.disabled).toBe(false)
 await event(button(root,'YAML'),'click');expect(all(root,'textarea')[0].value).toBe(serialize(expected))
 expect(api.mock.calls.filter(([path])=>path.includes('/publications'))).toHaveLength(0)
})
test('YAML inválido distingue diagnóstico e última projeção readonly; corrigir restaura edição',async()=>{
 const api=vi.fn().mockResolvedValueOnce({revision:2,yaml:commented,sha256:''}).mockResolvedValueOnce({valid:true,projection:projected})
 const {root}=setup(api);await settle();await event(button(root,'Formulário'),'click');await event(button(root,'YAML'),'click')
 await input(all(root,'textarea')[0],'script: [')
 api.mockResolvedValueOnce({valid:false,diagnostic:{code:'yaml',message:'Corrija a lista',line:1}})
 await event(button(root,'Formulário'),'click')
 expect(root.text).toContain('Última projeção válida');expect(root.text).toContain('não representam o YAML atual');expect(root.text).toContain('Corrija a lista')
 const field=all(root,'input').find(n=>n.props.id==='pipeline-field-pipeline')!
 expect(field.value).toBe('build');expect(field.props.readonly).toBe(true);expect(button(root,'Revisar alteração do Formulário').props.disabled).toBe(true)
 expect(button(root,'Publicar configuração').props.disabled).toBe(true)
 await event(button(root,'YAML'),'click');expect(all(root,'textarea')[0].value).toBe('script: [')
 const corrected={...projected,pipeline:'corrected'};await input(all(root,'textarea')[0],serialize(corrected))
 api.mockResolvedValueOnce({valid:true,projection:corrected});await event(button(root,'Formulário'),'click')
 const latest=all(root,'input').find(n=>n.props.id==='pipeline-field-pipeline')!
 expect(latest.value).toBe('corrected');expect(latest.props.readonly).toBe(false);expect(root.text).not.toContain('Última projeção válida')
})
test('campos provisórios bloqueiam nova publicação e preservam recuperação do snapshot pendente',async()=>{
 const api=vi.fn().mockResolvedValueOnce({revision:2,yaml:commented,sha256:''}).mockResolvedValueOnce({valid:true,projection:projected})
 const {root}=setup(api);await settle();await event(button(root,'Formulário'),'click')
 api.mockRejectedValueOnce(new Error('resposta perdida'));await event(button(root,'Publicar configuração'),'click')
 const sent=api.mock.calls.at(-1)![1] as {requestId:string;baseRevision:number;yaml:string}
 const field=all(root,'input').find(n=>n.props.id==='pipeline-field-pipeline')!
 await input(field,'release')
 expect(button(root,'Publicar configuração').props.disabled).toBe(true)
 expect(button(root,'Reenviar publicação').props.disabled).toBe(false)
 expect(button(root,'Consultar recibo de publicação').props.disabled).toBe(false)
 expect(root.text).toContain('Aplique ou cancele')
 api.mockResolvedValueOnce({requestId:sent.requestId,baseRevision:2,revision:3,sha256:await yamlHash(commented)})
 await event(button(root,'Reenviar publicação'),'click')
 expect(api.mock.calls.at(-1)).toEqual(['/projects/ec/publications',sent]);expect(sent.yaml).toBe(commented);expect(sent.baseRevision).toBe(2)
 expect(root.text).toContain('Publicação confirmada: r3')
})
