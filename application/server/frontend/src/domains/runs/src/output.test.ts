import { expect, test } from 'vitest'
import { artifact, outputLogs, type Output } from './output'
const empty:Output={logs:[],upload:null,parts:[]}
test('logs expõem sequência/canal, escapam controles e conservam HTML como texto',()=>{
 expect(outputLogs({...empty,logs:[{sequence:1,stream:'stderr',data:'1b3c7363726970743e',receipt:{}}]})).toEqual([{sequence:1,stream:'stderr',text:'\\u001b<script>'}])
 expect(()=>outputLogs({...empty,logs:[{sequence:2,stream:'stdout',data:'00',receipt:{}}]})).toThrow('Sequência')
 expect(()=>outputLogs({...empty,logs:[{sequence:1,stream:'input',data:'00',receipt:{}}]})).toThrow('canal')
})
test('staging com partes nunca libera artefato; recibo exige sequência/tamanho/hash',async()=>{
 const sha='e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
 expect(await artifact(empty)).toBeUndefined()
 expect(await artifact({...empty,upload:{size:1,sha256:sha,receipt:null},parts:[{sequence:1,data:'ff'}]})).toBeUndefined()
 expect(await artifact({...empty,upload:{size:0,sha256:sha,receipt:{}}})).toEqual(new Uint8Array())
 await expect(artifact({...empty,upload:{size:1,sha256:sha,receipt:{}},parts:[{sequence:1,data:'ff'}]})).rejects.toThrow('Integridade')
})
