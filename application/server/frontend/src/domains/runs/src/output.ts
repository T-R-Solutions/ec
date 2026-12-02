import { logText, verifiedArtifact } from './bytes'
export interface Attempt {
  attemptId:number; runId:number; ordinal:number; agentId:string; agentSessionId:string; fence:number; leaseUntil:string; state:string
  resultReceipt?: { exitCode?:number; reportedOutcome?:string; output?:{truncated?:boolean;artifactError?:string;lastSequence?:number;signal?:string} } | null
}
export interface Run {runId:number;revisionId:number;configHash:string;commit:string;state:string;cancelRequested:boolean;result:unknown;attempts:Attempt[]}
export interface Output {logs:{sequence:number;stream:string;data:string;receipt:unknown}[];upload:null|{size:number;sha256:string;receipt:unknown};parts:{sequence:number;data:string}[]}
export function outputLogs(value: Output) {
  return value.logs.map((log, i) => {
    if (log.sequence !== i + 1 || !['stdout', 'stderr'].includes(log.stream)) throw new Error('Sequência ou canal de log inválido')
    return { sequence: log.sequence, stream: log.stream, text: logText(log.data) }
  })
}
export async function artifact(value: Output): Promise<Uint8Array<ArrayBuffer> | undefined> {
  if (!value.upload?.receipt) return
  return verifiedArtifact(value.parts, value.upload.size, value.upload.sha256)
}
export function activeRun(run: Run) { return ['queued', 'assigned', 'running'].includes(run.state) }
