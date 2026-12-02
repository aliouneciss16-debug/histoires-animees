const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [a,b,out]=[+process.argv[2],+process.argv[3],process.argv[4]];fs.mkdirSync(out,{recursive:true});
const br=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await br.newPage({viewport:{width:720,height:1280}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()=='error')console.log('C',m.text())});
await p.goto('http://localhost:8123/pagebus.html');await p.waitForFunction('window.ready',{timeout:60000});await p.evaluate('document.fonts.ready');
for(let n=a;n<b;n++){await p.evaluate(`setTime(${n/30})`);await p.screenshot({path:`${out}/f_${String(n).padStart(4,'0')}.jpg`,type:'jpeg',quality:92})}
await br.close()})()
