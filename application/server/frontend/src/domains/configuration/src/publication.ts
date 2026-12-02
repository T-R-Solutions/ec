export interface PublicationRequest { readonly requestId: string; readonly baseRevision: number; readonly yaml: string }
export interface PublicationReceipt { requestId: string; baseRevision: number; revision: number; sha256: string }
export async function yamlHash(yaml: string): Promise<string> {
  return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(yaml))), b => b.toString(16).padStart(2, '0')).join('')
}
export async function matchesPublication(receipt: PublicationReceipt, request: PublicationRequest): Promise<boolean> {
  return !!receipt && receipt.requestId === request.requestId && receipt.baseRevision === request.baseRevision && receipt.revision === request.baseRevision + 1 && receipt.sha256 === await yamlHash(request.yaml)
}
