// Optional. Refresh numeric curves from the read-only UI project with Node 24.
import fs from 'node:fs'
import {stripTypeScriptTypes} from 'node:module'
const src='../RhineLabUI/src/'
let text=['boot-tracks','boot-logo-tracks','boot-orbit-tracks','boot-motion'].map(n=>fs.readFileSync(src+n+'.ts','utf8').replace(/^import .*$/gm,'')).join('\n')
const {bootMotion}=await import('data:text/javascript;base64,'+Buffer.from(stripTypeScriptTypes(text)).toString('base64'))
const {decryptionFrame}=await import('data:text/javascript;base64,'+Buffer.from(stripTypeScriptTypes(fs.readFileSync(src+'decryption.ts','utf8'))).toString('base64'))
const data={}
for(let f=169;f<673;f++){
 let a=bootMotion(f/25-5)
 if(f<487||f>568){delete a.scan;delete a.scanOrbit}
 if(f<229||f>=487)delete a.logo
 if(f>305)delete a.brand
 data[f]=a
}
for(let f=853;f<=990;f++)data[f]=decryptionFrame(f/25)
fs.writeFileSync('assets/motion.json',JSON.stringify(data,(k,v)=>typeof v==='number'?+v.toFixed(6):v))
