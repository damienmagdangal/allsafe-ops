window.addEventListener('message', async event => {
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
}, {once:true});