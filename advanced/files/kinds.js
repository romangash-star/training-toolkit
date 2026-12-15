/* What kind of file a link is, with a small icon. Used by /advanced/files/ and free to reuse.
   KIND.of(fileOrUrl)  -> 'xlsx'|'csv'|'pdf'|'docx'|'link'|'map'|'api'   (also takes a kind name such as 'PDF', 'Excel', 'Word', 'CSV')
   KIND.icon(kind)     -> inline SVG string, with role="img" and a Hebrew aria-label; KIND.icon(kind,true): decorative (aria-hidden), for next to a text that already names the kind
   KIND.label(kind)    -> Hebrew label, e.g. 'קובץ PDF'
   KIND.color(kind)    -> its color
   KIND.order          -> the kinds in display order */
(()=>{
  'use strict';
  const L={xlsx:'קובץ Excel',csv:'קובץ CSV',pdf:'קובץ PDF',docx:'קובץ Word',link:'קישור לאתר',map:'מפה',api:'API או JSON'};
  const C={xlsx:'#1d6f42',csv:'#0f6b5c',pdf:'#b42318',docx:'#2b579a',link:'#545b69',map:'#8a5300',api:'#6b3fa0'};
  const NAMES={excel:'xlsx',xlsx:'xlsx',xls:'xlsx',csv:'csv',pdf:'pdf',word:'docx',docx:'docx',doc:'docx',link:'link',web:'link',map:'map',gis:'map',api:'api',json:'api'};
  function of(x){
    const s=String(x||'').trim(), low=s.toLowerCase();
    if(NAMES[low]) return NAMES[low];
    let path=low;
    try{ const u=new URL(s,location.href); path=(u.pathname+'?'+u.search).toLowerCase(); if(/govmap|arcgis|\/maps?\b|mapserver|featureserver|gis\./.test(u.hostname+u.pathname.toLowerCase())) return 'map'; }catch(e){}
    if(/\.(xlsx|xlsm|xls)(\?|$)/.test(path)) return 'xlsx';
    if(/\.csv(\?|$)|format=csv/.test(path)) return 'csv';
    if(/\.pdf(\?|$)|getpdffile/.test(path)) return 'pdf';
    if(/\.(docx|doc)(\?|$)/.test(path)) return 'docx';
    if(/\.(kml|kmz|geojson|shp)(\?|$)/.test(path)) return 'map';
    if(/\.json(\?|$)|\/api\/|datastore_search/.test(path)) return 'api';
    return 'link';
  }
  /* a page with a folded corner and a colored tag for files; a chain, a pin or braces for the rest */
  const page=(c,t)=>`<path d="M5 1.5h9l5 5v16H5z" fill="#fff" stroke="${c}" stroke-width="1.5" stroke-linejoin="round"/><path d="M14 1.5v5h5" fill="none" stroke="${c}" stroke-width="1.5" stroke-linejoin="round"/><rect x="1.5" y="12" width="${t.length>3?21:18}" height="8" rx="1" fill="${c}"/><text x="${t.length>3?12:10.5}" y="18.3" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-size="6.6" font-weight="700" fill="#fff" direction="ltr">${t}</text>`;
  const G={
    xlsx:c=>page(c,'XLS'), csv:c=>page(c,'CSV'), pdf:c=>page(c,'PDF'), docx:c=>page(c,'DOC'),
    link:c=>`<path d="M10.2 13.8a4 4 0 0 0 5.7 0l3.3-3.3a4 4 0 0 0-5.7-5.7l-1.2 1.2" fill="none" stroke="${c}" stroke-width="2" stroke-linecap="round"/><path d="M13.8 10.2a4 4 0 0 0-5.7 0l-3.3 3.3a4 4 0 0 0 5.7 5.7l1.2-1.2" fill="none" stroke="${c}" stroke-width="2" stroke-linecap="round"/>`,
    map:c=>`<path d="M12 22s7-6.6 7-12.2A7 7 0 0 0 5 9.8C5 15.4 12 22 12 22z" fill="${c}"/><circle cx="12" cy="9.8" r="2.6" fill="#fff"/>`,
    api:c=>`<path d="M8.5 4C6 4 6.5 7 6.5 9S5 12 4 12c1 0 2.5 1 2.5 3s-.5 5 2 5M15.5 4c2.5 0 2 3 2 5s1.5 3 2.5 3c-1 0-2.5 1-2.5 3s.5 5-2 5" fill="none" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>`
  };
  const icon=(k,plain)=>{ k=G[k]?k:of(k); return `<svg class="kind kind-${k}" viewBox="0 0 24 24" width="24" height="24" ${plain?'aria-hidden="true"':`role="img" aria-label="${L[k]}"`} focusable="false">${plain?'':`<title>${L[k]}</title>`}${G[k](C[k])}</svg>`; };
  window.KIND={of,icon,label:k=>L[G[k]?k:of(k)],color:k=>C[G[k]?k:of(k)],order:['xlsx','csv','pdf','docx','link','map','api']};
})();
