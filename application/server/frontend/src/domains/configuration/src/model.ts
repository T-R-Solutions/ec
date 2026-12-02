import contract from '../../../../../../contracts/pipeline-v1.json'
export const apiVersion = contract.constants.API_VERSION.value
export const resourceKind = contract.constants.RESOURCE_KIND.value
export const fields = Object.freeze(contract.fields)

export type Model = Record<typeof fields[number], string>
export type Field = keyof Model
export const identityFields: readonly Field[] = ['apiVersion', 'kind', 'project']
export interface Validation { valid: boolean; projection?: Model; diagnostic?: {code:string;message:string;line?:number;column?:number;field?:string} }
export function isModel(value: unknown): value is Model {
  return !!value && typeof value === 'object' && Object.keys(value).length === fields.length && fields.every(key => typeof (value as Model)[key] === 'string')
}
export function sameModel(left: Model, right: unknown): right is Model {
  return isModel(right) && fields.every(key => left[key] === right[key])
}
export function emptyModel(project: string): Model {
  return {apiVersion, kind:resourceKind, project, pipeline:'', repository:'', commit:'', script:'', timeoutSeconds:'', artifact:''}
}
export function serialize(model: Model): string {
  // YAML double quotes accept these escapes. Escaping also prevents YAML line folding
  // or raw control characters from changing a string accepted by JSON.stringify.
  const quoted = (value: string) => JSON.stringify(value).replace(/[\u007f-\u009f\u2028\u2029\ufeff]/g, char => '\\u' + char.charCodeAt(0).toString(16).padStart(4, '0'))
  return fields.map(k => quoted(k) + ': ' + quoted(model[k]) + '\n').join('')
}
export const seed = (project: string) => serialize({apiVersion,kind:resourceKind,project,pipeline:'build',repository:'/tmp/source',commit:'0'.repeat(40),script:'printf ok > result.txt',timeoutSeconds:'30',artifact:'result.txt'})
