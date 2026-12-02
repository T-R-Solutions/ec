import { expect, test } from 'vitest'
import { parseRoute, projectHref } from './navigation'
test('hash identifica projetos e seções, incluindo nomes codificados e execução positiva', () => {
 expect(parseRoute('')).toEqual({view:'home'})
 expect(parseRoute('#/')).toEqual({view:'home'})
 expect(parseRoute(projectHref('time com espaço'))).toEqual({view:'project',project:'time com espaço'})
 expect(parseRoute(projectHref('alpha','configuration'))).toEqual({view:'configuration',project:'alpha'})
 expect(parseRoute(projectHref('alpha','runs',42))).toEqual({view:'runs',project:'alpha',runId:42})
})
test('âncoras de foco não mudam rota; paths desconhecidos e codificação inválida falham fechados', () => {
 expect(parseRoute('#workspace-content')).toBeUndefined()
 expect(parseRoute('#access-content')).toBeUndefined()
 for(const hash of ['#/projects/a/configuration/1','#/projects/a/runs/0','#/projects/a/runs/-1','#/projects/a/runs/9007199254740992','#/projects/%2F','#/projects/%00','#/projects/%E0%A4%A','#/unknown','#x']) expect(parseRoute(hash)).toEqual({view:'missing'})
})
