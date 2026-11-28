import {attachmentPattern, createVisual, documentFragment} from './vendor/editor.js';

function element(tag, className, content) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (content !== undefined) node.textContent = content;
  return node;
}
function action(label, handler) {
  const button = element('button','',label);
  button.type = 'button';
  button.addEventListener('click', handler);
  return button;
}
function loadStyle() {
  if (document.querySelector('link[data-allsafe-editor]')) return;
  const link = element('link');
  link.dataset.allsafeEditor = '';
  link.rel = 'stylesheet';
  link.href = new URL('./vendor/editor.css',import.meta.url).href;
  document.head.append(link);
}

function diagramFrame(source) {
  const details = element('details');
  details.append(element('summary','','Diagram source'), element('pre','',source));
  const figure = element('figure','knowledge-diagram');
  if (source.length > 12000) {
    figure.append(element('p','muted','Diagram exceeds the 12,000 character preview limit.'), details);
    return figure;
  }
  const frame = element('iframe');
  frame.title = 'Knowledge article diagram';
  frame.sandbox = 'allow-scripts';
  frame.referrerPolicy = 'no-referrer';
  frame.src = new URL('./vendor/diagram.html',import.meta.url).href;
  frame.addEventListener('load', () => {
    const channel = new MessageChannel();
    channel.port1.onmessage = event => {
      if (Number.isFinite(event.data)) frame.height = String(Math.min(850, Math.max(120,event.data)));
      channel.port1.close();
    };
    // Sandboxing gives each diagram a unique opaque origin. It receives only this diagram.
    frame.contentWindow.postMessage({diagram:source, dark:document.documentElement.dataset.theme !== 'light'},'*',[channel.port2]);
  },{once:true});
  figure.append(frame,details);
  return figure;
}

export async function renderMarkdown(root, markdown) {
  loadStyle();
  const fragment = documentFragment(String(markdown ?? ''));
  // Resolve portable article references in prose without rewriting code or existing links.
  const walker = document.createTreeWalker(fragment, NodeFilter.SHOW_TEXT);
  const references = [];
  while (walker.nextNode()) {
    const node = walker.currentNode;
    if (!node.parentElement?.closest('pre,code,a') && node.data.includes('[[')) references.push(node);
  }
  for (const node of references) {
    const parts = node.data.split(/(\[\[(?:KB|SOP|RCA)-\d{4}-\d{4,}\]\])/g);
    if (parts.length === 1) continue;
    node.replaceWith(...parts.map((part, index) => {
      if (index % 2 === 0) return document.createTextNode(part);
      const id = part.slice(2,-2);
      const link = element('a','',id);
      link.href = '#article/'+id;
      return link;
    }));
  }
  for (const code of fragment.querySelectorAll('pre > code.language-mermaid')) {
    code.parentNode.replaceWith(diagramFrame(code.textContent));
  }
  // Turn GFM alert syntax into a styled callout. The label remains visible in text.
  for (const quote of fragment.querySelectorAll('blockquote')) {
    if (/^\[!(?:NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]/i.test(quote.textContent.trim())) quote.classList.add('callout');
  }
  root.classList.add('prose');
  root.replaceChildren(fragment);
}

// draftKey must include the signed-in user and article or compose ID.
export async function mountEditor(root,{markdown = '',draftKey,onChange,onUpload}={}) {
  loadStyle();
  let value = String(markdown);
  let saved = value;
  const key = draftKey ? 'allsafe-ops:kb-draft:'+draftKey : null;
  let mode = 'markdown';
  let visual = null;
  let baselineDoc = null;
  let approved = false;
  let busy = false;
  let closed = false;
  const controls = element('div','editor-toolbar');
  controls.setAttribute('aria-label','Article editing tools');
  const notice = element('div');
  notice.setAttribute('role','status');
  const recovery = element('div');
  const body = element('div','knowledge-edit-body');
  const text = element('textarea','editor');
  text.value = value;
  text.spellcheck = false;
  text.setAttribute('aria-label','Article Markdown');
  const preview = element('div','panel-body');
  const rich = element('div','knowledge-rich');
  const choice = element('div');
  const buttons = {};
  root.replaceChildren(controls, recovery, notice, choice, body);
  body.append(text);
  function notify(message) { notice.textContent = message; }
  function removeDraft() {
    if (key) try { localStorage.removeItem(key); } catch { /* Session storage may be disabled. */ }
  }
  function changed(next) {
    if (closed || value === next) return;
    value = next;
    if (key) {
      try {
        if (value === saved) removeDraft();
        else localStorage.setItem(key,JSON.stringify({text:value}));
      } catch { notify('Browser draft storage is unavailable. Save your changes before leaving.'); }
    }
    onChange?.(value);
  }
  function syncRich() {
    if (!visual || !approved || mode !== 'visual' || closed) return;
    const doc = visual.doc();
    if (doc.eq(baselineDoc)) return;
    const next = visual.markdown();
    baselineDoc = doc;
    changed(next);
  }
  function canEdit() {
    return !closed && !busy && (mode === 'markdown' || (mode === 'visual' && approved));
  }
  function insertMarkdown(snippet) {
    if (!canEdit()) return;
    if (mode === 'visual') {
      visual.insert(snippet);
      syncRich();
    } else {
      text.setRangeText(snippet,text.selectionStart,text.selectionEnd,'end');
      changed(text.value);
      text.focus();
    }
  }
  async function upload(file) {
    if (typeof onUpload !== 'function') throw Error('Save the article before adding an attachment.');
    try {
      const url = await onUpload(file);
      if (typeof url !== 'string' || !attachmentPattern.test(url)) throw Error('The server returned an invalid attachment URL.');
      return url;
    } catch (error) { notify(error.message || 'The upload failed.'); throw error; }
  }
  const modes = {markdown:'Markdown',visual:'Visual',preview:'Preview'};
  function setControls() {
    for (const [key,button] of Object.entries(buttons)) {
      button.classList.toggle('primary',key===mode);
      button.setAttribute('aria-pressed',String(key===mode));
      button.disabled = busy;
    }
    attachButton.disabled = !canEdit() || !onUpload;
    diagramButton.disabled = !canEdit();
    calloutButton.disabled = !canEdit();
  }
  async function openMode(next,force=false) {
    if (busy || closed || (mode===next && !force)) return;
    busy = true;
    setControls();
    syncRich();
    const previousVisual = visual;
    visual=null; approved=false;
    try {
      if (previousVisual) await previousVisual.destroy();
      if (closed) return;
      mode=next;
      choice.replaceChildren();
      notify('');
      if (next==='markdown') {
        text.value=value;
        body.replaceChildren(text);
      } else if (next==='preview') {
        body.replaceChildren(preview);
        await renderMarkdown(preview,value);
      } else {
        body.replaceChildren(rich);
        visual = await createVisual(rich,value,syncRich,upload);
        if (closed) { await visual.destroy(); visual=null; return; }
        const normalized=visual.markdown();
        baselineDoc=visual.doc();
        // Keep byte-exact source until the user explicitly accepts the editor's conversion.
        if (normalized!==value && value) {
          visual.editable(false);
          rich.inert=true;
          const diff = element('details');
          diff.append(element('summary','','Review converted Markdown'),element('pre','',normalized));
          const allow = action('Accept conversion and edit',()=>{
            changed(normalized);
            approved=true; rich.inert=false; visual.editable(true);
            choice.replaceChildren(); setControls();
          });
          choice.append(element('p','notice','The visual editor reformats this source. Compare the converted Markdown before editing.'),diff,allow);
        } else { approved=true; rich.inert=false; }
      }
    } catch {
      if (visual) await visual.destroy();
      visual=null; approved=false; mode='markdown';
      choice.replaceChildren(); text.value=value; body.replaceChildren(text);
      notify('Visual rendering failed. Your Markdown is preserved.');
    } finally { busy=false; if(!closed) setControls(); }
  }
  for (const [key,label] of Object.entries(modes)) {
    buttons[key] = action(label,()=>void openMode(key));
    controls.append(buttons[key]);
  }
  const file = element('input');
  file.type='file'; file.hidden=true;
  const attachButton=action('Attach file',()=>file.click());
  file.addEventListener('change',async ()=>{
    const attachment=file.files[0];
    file.value='';
    if(!attachment) return;
    const originalMode=mode;
    try {
      const url=await upload(attachment);
      if (mode!==originalMode || !canEdit()) { notify('Attachment uploaded. Reopen the article attachments to insert the link.'); return; }
      const label=attachment.name.replace(/[\[\]\\\r\n]/g,' ').slice(0,120) || 'Attachment';
      const isImage=['image/png','image/jpeg','image/gif','image/webp'].includes(attachment.type);
      insertMarkdown((isImage?'!':'')+'['+label+']('+url+')');
    } catch { /* upload already put a readable error next to the controls. */ }
  });
  const diagramButton=action('Insert diagram',()=>insertMarkdown('\n\n```mermaid\nflowchart LR\n    Request --> Review\n```\n\n'));
  const calloutButton=action('Insert callout',()=>insertMarkdown('\n\n> [!NOTE]\n> Add a note here.\n\n'));
  controls.append(attachButton,file,diagramButton,calloutButton);
  text.addEventListener('input',()=>changed(text.value));
  window.addEventListener('pagehide',syncRich);
  if (key) {
    try {
      const stored=JSON.parse(localStorage.getItem(key));
      if (typeof stored?.text==='string' && stored.text!==value) {
        recovery.append(element('p','notice','This browser has an unsaved version of this article.'),
          action('Restore draft',async ()=>{
            if(busy) return;
            await openMode('markdown');
            text.value=stored.text; changed(stored.text); recovery.replaceChildren();
          }),
          action('Discard saved draft',()=>{removeDraft(); recovery.replaceChildren();}));
      }
    } catch { notify('Browser draft storage is unavailable.'); }
  }
  setControls();
  return {
    getMarkdown:()=>{syncRich(); return value;},
    setMarkdown:async next=>{
      if (busy) throw Error('Please finish switching editor modes.');
      await openMode('markdown'); changed(String(next)); text.value=value;
    },
    clearDraft:()=>{syncRich(); saved=value; removeDraft(); recovery.replaceChildren();},
    destroy:async ()=>{
      syncRich(); closed=true;
      window.removeEventListener('pagehide',syncRich);
      if(visual){const editor=visual; visual=null; await editor.destroy();}
      root.replaceChildren();
    },
  };
}
