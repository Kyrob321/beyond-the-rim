import {build} from 'esbuild'; import fs from 'fs'; import zlib from 'zlib';
const r=await build({entryPoints:['src/main.js'],bundle:true,minify:true,write:false,format:'iife',logLevel:'error'});
const js=r.outputFiles[0].text.replaceAll('</script','<\\/script'),css=fs.readFileSync('src/style.css','utf8');
fs.writeFileSync('dist/beyond-the-rim.html',`<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Beyond the Rim</title><style>${css}</style></head><body><canvas id="c"></canvas><div id="hud"></div><div id="ui"></div><script>${js}</script></body></html>`);
const T={};for(const f of fs.readdirSync('assets/tex'))T[f.replace('.jpg','')]=fs.readFileSync('assets/tex/'+f).toString('base64');
fs.writeFileSync('dist/data/tex.js',`__TEX(${JSON.stringify(T)})`);
console.log('built',fs.readdirSync('dist/data').map(f=>f+' '+(fs.statSync('dist/data/'+f).size/1e6).toFixed(1)+'MB').join(', '));
