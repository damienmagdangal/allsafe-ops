import { CrepeBuilder } from '@milkdown/crepe/builder';
import { imageBlock } from '@milkdown/crepe/feature/image-block';
import { listItem } from '@milkdown/crepe/feature/list-item';
import { table } from '@milkdown/crepe/feature/table';
import { topBar } from '@milkdown/crepe/feature/top-bar';
import { linkTooltip } from '@milkdown/crepe/feature/link-tooltip';
import { editorViewCtx, editorViewOptionsCtx } from '@milkdown/kit/core';
import { insert } from '@milkdown/kit/utils';
import { Marked } from 'marked';
import DOMPurify from 'dompurify';
import hljs from 'highlight.js/lib/core';
import bash from 'highlight.js/lib/languages/bash';
import json from 'highlight.js/lib/languages/json';
import python from 'highlight.js/lib/languages/python';
import ini from 'highlight.js/lib/languages/ini';
import yaml from 'highlight.js/lib/languages/yaml';
import '@milkdown/crepe/theme/common/prosemirror.css';
import '@milkdown/crepe/theme/common/reset.css';
import '@milkdown/crepe/theme/common/image-block.css';
import '@milkdown/crepe/theme/common/link-tooltip.css';
import '@milkdown/crepe/theme/common/list-item.css';
import '@milkdown/crepe/theme/common/table.css';
import '@milkdown/crepe/theme/common/top-bar.css';
import '@milkdown/crepe/theme/frame-dark.css';

for (const [name, grammar] of Object.entries({bash, json, python, ini, yaml})) {
  hljs.registerLanguage(name, grammar);
}
export const attachmentPattern = /^\/api\/files\/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/i;

export function linkAllowed(href) {
  if (attachmentPattern.test(href) || /^#[\w/.-]+$/.test(href)) return true;
  if (typeof href !== 'string' || !/^https?:\/\//i.test(href) || /[\\\s]/.test(href)) return false;
  try {
    const url = new URL(href);
    return Boolean(url.hostname) && !url.username && !url.password;
  } catch { return false; }
}

function escapeText(text) {
  return String(text).replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
}

const parser = new Marked({gfm: true, renderer: {
  html({text}) { return escapeText(text); },
  link({href,tokens}) {
    const label = this.parser.parseInline(tokens);
    if (!linkAllowed(href)) return label;
    return '<a href="' + escapeText(href) + '" rel="noreferrer noopener">' + label + '</a>';
  },
  image({href, text}) {
    const label = escapeText(text);
    if (!attachmentPattern.test(href)) return label || '[External image omitted]';
    return '<img loading="lazy" src="' + escapeText(href) + '" alt="' + label + '">';
  },
  code({text, lang = ''}) {
    const name = lang.trim().split(/\s/)[0].toLowerCase();
    const content = hljs.getLanguage(name) ? hljs.highlight(text, {language:name}).value : escapeText(text);
    const attr = /^[\w-]+$/.test(name) ? ' class="language-' + name + '"' : '';
    return '<pre><code' + attr + '>' + content + '</code></pre>';
  },
}});
export function documentFragment(markdown) {
  return DOMPurify.sanitize(parser.parse(markdown), {
    ALLOWED_TAGS:['a','p','h1','h2','h3','h4','h5','h6','strong','em','del','pre','code','span','ul','li','ol','input','img','br','hr','blockquote','table','thead','tbody','tr','th','td'],
    ALLOWED_ATTR:['href','src','alt','class','rel','type','checked','disabled','start','loading'],
    ALLOW_DATA_ATTR:false, RETURN_DOM_FRAGMENT:true,
  });
}

export async function createVisual(parent, markdown, onInput, upload) {
  const crepe = new CrepeBuilder({ root: parent, defaultValue: markdown })
    .addFeature(listItem)
    .addFeature(table)
    .addFeature(imageBlock, {
      onUpload:upload, proxyDomURL:url => attachmentPattern.test(url) ? url : '',
      inlineUploadPlaceholderText:'Attachment URL', blockUploadPlaceholderText:'Attachment URL',
    })
    .addFeature(linkTooltip)
    .addFeature(topBar);
  crepe.editor.config(ctx => ctx.update(editorViewOptionsCtx, prev => ({
    ...prev,
    attributes:{'aria-label':'Visual article editor','role':'textbox','aria-multiline':'true'},
    // The upload handler and Markdown parser own media. Avoid inserting live clipboard HTML.
    transformPastedHTML:html => DOMPurify.sanitize(html,{FORBID_TAGS:['img','picture','audio','video','iframe','source','style','svg','math','object','embed'], FORBID_ATTR:['style','src','srcset','background']}),
  })));
  const safeClick = event => {
    const anchor = event.target.closest?.('a');
    if (anchor && !linkAllowed(anchor.getAttribute('href'))) {
      event.preventDefault();
      event.stopImmediatePropagation();
    }
  };
  parent.addEventListener('click', safeClick, true);
  parent.addEventListener('auxclick', safeClick, true);
  crepe.on(listener => listener.updated(() => onInput()));
  try { await crepe.create(); }
  catch (error) { await crepe.destroy(); throw error; }
  return {
    markdown:() => crepe.getMarkdown(),
    editable:enabled => crepe.setReadonly(!enabled),
    doc:() => crepe.editor.action(ctx => ctx.get(editorViewCtx).state.doc),
    insert:markdown => crepe.editor.action(insert(markdown)),
    destroy:async () => {
      parent.removeEventListener('click',safeClick,true);
      parent.removeEventListener('auxclick',safeClick,true);
      await crepe.destroy();
    },
  };
}
