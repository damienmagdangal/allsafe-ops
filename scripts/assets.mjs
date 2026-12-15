import {build} from 'esbuild';
import {mkdir, readFile, readdir, writeFile, copyFile} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const output = path.join(root, 'allsafe_ops/static/vendor');
await mkdir(output, {recursive:true});
const options = {absWorkingDir:root, bundle:true, format:'esm', target:['es2022'], minify:true, legalComments:'eof', metafile:true, logLevel:'warning'};
await build({...options, entryPoints:['web/editor-entry.js'], outfile:path.join(output,'editor.js')});
await build({...options, stdin:{
  contents:"export {Terminal} from '@xterm/xterm'; export {FitAddon} from '@xterm/addon-fit'; import '@xterm/xterm/css/xterm.css';",
  resolveDir:root, sourcefile:'terminal-entry.js'
}, outfile:path.join(output,'terminal.js')});
await copyFile(path.join(root,'node_modules/mermaid/dist/mermaid.min.js'),path.join(output,'mermaid.js'));

// The iframe receives only a diagram and cannot share the application's origin.
const frameScript = `window.addEventListener('message', async event => {
  if (event.source !== parent || typeof event.data?.diagram !== 'string') return;
  const out = document.querySelector('main');
  try {
    const input = event.data.diagram;
    if (input.length > 12000 || input.includes('%%{') || /^---/m.test(input)) throw Error();
    mermaid.initialize({startOnLoad:false,securityLevel:'strict',suppressErrorRendering:true,
      maxTextSize:12000,maxEdges:150,htmlLabels:false,theme:event.data.dark?'dark':'default'});
    const {svg} = await mermaid.render('allsafeDiagram',input);
    out.innerHTML=svg;
    out.querySelectorAll('a,image,foreignObject,script').forEach(el=>{
      if (el.localName==='a') el.replaceWith(...el.childNodes); else el.remove();
    });
    out.setAttribute('aria-label','Rendered diagram');
  } catch {out.textContent='The diagram could not be rendered. Review the source below.';}
  event.ports[0]?.postMessage(Math.min(850,Math.max(120,out.offsetHeight+12)));
}, {once:true});`;
await writeFile(path.join(output,'frame.js'),frameScript);
await writeFile(path.join(output,'diagram.html'),`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; connect-src 'none'; img-src 'none'; font-src 'none'; base-uri 'none'; form-action 'none'"><title>Allsafe Ops diagram</title><style>body{font:16px system-ui;margin:0;color:#8497a8}main{padding:6px}svg{height:auto;max-width:100%}a{pointer-events:none}</style></head><body><main>Rendering diagram…</main><script src="mermaid.js"></script><script src="frame.js"></script></body></html>`);

// Include the license files from the locked packages, including bundled dependencies.
const lock=JSON.parse(await readFile(path.join(root,'package-lock.json'),'utf8'));
const notices=[];
for(const [dir,meta] of Object.entries(lock.packages).sort(([a],[b])=>a.localeCompare(b))){
  if(!dir || meta.optional || meta.dev) continue;
  const absolute=path.join(root,dir);
  const files=(await readdir(absolute)).filter(file=>/^(licen[cs]e|copying|notice|third.party.notices)([.\-_ ].*)?$/i.test(file));
  const pkg=JSON.parse(await readFile(path.join(absolute,'package.json'),'utf8'));
  notices.push('\n'+pkg.name+' '+pkg.version+' — '+(pkg.license??'See package metadata'));
  for(const file of files.sort()){
    try{notices.push(file+'\n'+(await readFile(path.join(absolute,file),'utf8')).trim());}
    catch(error){if(error.code!=='EISDIR') throw error;}
  }
}
await writeFile(path.join(output,'THIRD_PARTY_LICENSES.txt'),notices.join('\n\n')+'\n');

const overrides = `
.knowledge-rich .milkdown {
 --crepe-color-background:var(--page);--crepe-color-on-background:var(--text);
 --crepe-color-surface:var(--surface-raised);--crepe-color-surface-low:var(--surface);
 --crepe-color-on-surface:var(--text);--crepe-color-on-surface-variant:var(--muted);
 --crepe-color-outline:var(--border-strong);--crepe-color-primary:var(--accent);
 --crepe-color-secondary:var(--accent-deep);--crepe-color-on-secondary:var(--accent);
 --crepe-color-hover:var(--surface-hover);--crepe-color-selected:var(--accent-deep);
 --crepe-color-inline-code:var(--info);--crepe-color-inline-area:var(--surface-raised);
 --crepe-font-title:var(--font);--crepe-font-default:var(--font);--crepe-font-code:var(--mono);
 border:1px solid var(--border-strong);border-radius:.4rem;
}
.knowledge-rich .milkdown .ProseMirror {padding:1rem;min-height:15rem;}
.knowledge-rich .milkdown :focus-visible {outline:2px solid var(--accent);outline-offset:1px;}
.knowledge-rich .milkdown :is(img,table) {max-width:100%;}
.knowledge-edit-body>textarea {width:100%;min-height:15rem;}
.knowledge-diagram {margin:.75rem 0;}
.knowledge-diagram iframe {display:block;width:100%;border:0;}
.prose :is(.hljs-keyword,.hljs-literal,.hljs-selector-tag) {color:var(--info);}
.prose :is(.hljs-string,.hljs-attr,.hljs-title) {color:var(--accent);}
.prose :is(.hljs-number,.hljs-built_in) {color:var(--warn);}
.prose .hljs-comment {color:var(--muted);}
`;
await writeFile(path.join(output,'editor.css'),(await readFile(path.join(output,'editor.css'),'utf8'))+overrides);

const pg = path.join(root,'node_modules/@electric-sql/pglite/dist');
for(const file of ['pglite.wasm','initdb.wasm','pglite.data']) await copyFile(path.join(pg,file),path.join(output,file));
await build({...options,stdin:{contents:"export {PGlite} from '@electric-sql/pglite'; export {parse} from 'pgsql-ast-parser';",resolveDir:root},outfile:path.join(output,'postgres.js'),external:['node:*']});
await build({...options,stdin:{contents:"import hljs from 'highlight.js/lib/core'; import sql from 'highlight.js/lib/languages/sql'; hljs.registerLanguage('sql',sql); export default hljs;",resolveDir:root},outfile:path.join(output,'sql-highlight.js')});
