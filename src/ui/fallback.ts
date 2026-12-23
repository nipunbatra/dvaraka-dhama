import {T} from './text'; import {sourcesHTML} from './sources';
/** no WebGL 2: the texts are still worth reading */
export function fallback(){ document.body.style.overflow='auto'; document.body.innerHTML=`<div class="room src" style="position:static"><div class="w"><h1>${T('title')}</h1><p class="in">${T('nowebgl')}</p>${sourcesHTML()}</div></div>`; }
