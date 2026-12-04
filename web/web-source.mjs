// Native PRIMORA website source parser. Emits WebsiteProgram AST v2.
export class WebSourceError extends Error {}
const presets = {
  streetwear: { colors: { primary: "#D6FF3F", background: "#10110E", surface: "#1B1D18", text: "#F5F5EF", muted: "#B4B8AA", border: "#34382D" }, fonts: { body: "Arial, sans-serif", heading: "Arial, sans-serif" }, spacing: { section: "5rem" }, radius: { card: "1.25rem" } },
  minimal: { colors: { primary: "#222222", background: "#FFFFFF", surface: "#F5F5F5", text: "#171717", muted: "#666666", border: "#DDDDDD" }, fonts: { body: "Arial, sans-serif", heading: "Arial, sans-serif" }, spacing: { section: "4rem" }, radius: { card: "0.5rem" } },
  studio: { colors: { primary: "#2E6BFF", background: "#0B0B0F", surface: "#171923", text: "#F7F8FA", muted: "#A7ADBA", border: "#303544" }, fonts: { body: "Arial, sans-serif", heading: "Arial, sans-serif" }, spacing: { section: "5rem" }, radius: { card: "1rem" } },
};
const quoted = '"(?:\\\\.|[^"\\\\])*"';
function str(raw, line) { try { const v = JSON.parse(raw); if (typeof v !== "string") throw 0; return v; } catch { throw new WebSourceError(`Line ${line}: invalid quoted string.`); } }
function match(line, pattern) { return line.match(new RegExp(pattern, "i")); }
export function parseWebSource(source) {
  if (typeof source !== "string") throw new TypeError("PRIMORA website source must be text.");
  if (source.length > 50000) throw new WebSourceError("Website source exceeds the 50,000-character limit.");
  const lines = source.split(/\r?\n/).map((raw,i)=>({line:i+1,text:raw.trim()})).filter(x=>x.text && !x.text.startsWith("#"));
  if (!lines.length || !/^site\s/.test(lines[0].text)) throw new WebSourceError('Line 1: a website project must begin with site "Your brand".');
  let i=0;
  function parseBlock(context, depth=0) {
    if (depth>24) throw new WebSourceError("Website blocks are nested too deeply (24 limit).");
    const out=[];
    while(i<lines.length) {
      const {line,text}=lines[i], word=text.split(/\s+/)[0].toLowerCase();
      if(word==="end") break;
      i++;
      let n=null, m;
      if(word==="site" && context==="root") {
        m=match(text,`^site\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write site "Brand name".`);
        n={kind:"Site",name:str(m[1],line),children:parseBlock("site",depth+1)};
      } else if(word==="theme" && context==="site") {
        m=match(text,`^theme\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write theme "streetwear".`);
        const preset=str(m[1],line).toLowerCase(); if(!presets[preset]) throw new WebSourceError(`Line ${line}: unknown theme '${preset}'.`);
        const children=parseBlock("theme",depth+1), tokens=structuredClone(presets[preset]);
        for(const c of children){if(c.kind!=="Color") throw new WebSourceError(`Line ${c.line}: only color tokens are allowed inside theme.`);tokens.colors[c.name]=c.value;}
        n={kind:"Theme",preset,tokens,children:[]};
      } else if(word==="page" && context==="site") {
        m=match(text,`^page\\s+(${quoted})\\s+at\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write page "Home" at "/".`);
        const route=str(m[2],line); if(!route.startsWith("/") || route.startsWith("//")) throw new WebSourceError(`Line ${line}: page route must start with one slash.`);
        n={kind:"Page",title:str(m[1],line),route,children:parseBlock("page",depth+1)};
      } else if(word==="section" && ["page","section"].includes(context)) {
        m=match(text,`^section\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write section "Hero".`);
        n={kind:"Section",label:str(m[1],line),children:parseBlock("section",depth+1)};
      } else if(word==="container" && ["page","section","card"].includes(context)) {
        m=match(text,"^container(?:\\s+(narrow|standard|wide|full))?$"); if(!m) throw new WebSourceError(`Line ${line}: invalid container width.`);
        n={kind:"Container",width:(m[1]||"standard").toLowerCase(),children:parseBlock("container",depth+1)};
      } else if(word==="grid" && ["page","section","container"].includes(context)) {
        m=match(text,"^grid(?:\\s+min\\s+([0-9]+(?:\\.[0-9]+)?(?:px|rem)))?$"); if(!m) throw new WebSourceError(`Line ${line}: write grid or grid min 16rem.`);
        n={kind:"Grid",minItemWidth:m[1]||"16rem",gap:"1.25rem",children:parseBlock("grid",depth+1)};
      } else if(word==="card" && ["grid","section","container"].includes(context)) {
        m=match(text,`^card\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write card "Product name".`);
        n={kind:"Card",title:str(m[1],line),children:parseBlock("card",depth+1)};
      } else if(word==="header" && context==="page") {
        m=match(text,`^header\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write header "Brand name".`);
        n={kind:"Header",brand:str(m[1],line),children:parseBlock("header",depth+1)};
      } else if(word==="nav" && context==="header") {
        m=match(text,`^nav(?:\\s+(${quoted}))?$`); if(!m) throw new WebSourceError(`Line ${line}: invalid nav declaration.`);
        n={kind:"Navigation",label:m[1]?str(m[1],line):"Main navigation",children:parseBlock("nav",depth+1)};
      } else if(word==="footer" && context==="page" && text.toLowerCase()==="footer") {
        n={kind:"Footer",children:parseBlock("footer",depth+1)};
      } else if(word==="color" && context==="theme") {
        m=match(text,`^color\\s+([A-Za-z][A-Za-z0-9]*)\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write color primary "#D6FF3F".`);
        const token=m[1], value=str(m[2],line);
        if(!["primary","background","surface","text","muted","border"].includes(token)) throw new WebSourceError(`Line ${line}: unknown color token '${token}'.`);
        if(!/^#[0-9a-f]{6}$/i.test(value)) throw new WebSourceError(`Line ${line}: color values must use #RRGGBB format.`);
        n={kind:"Color",name:token,value,line};
      } else if(word==="description" && context==="page") {
        m=match(text,`^description\\s+(${quoted})// Native PRIMORA website source parser. Emits WebsiteProgram AST v2.
export class WebSourceError extends Error {}
const presets = {
  streetwear: { colors: { primary: "#D6FF3F", background: "#10110E", surface: "#1B1D18", text: "#F5F5EF", muted: "#B4B8AA", border: "#34382D" }, fonts: { body: "Arial, sans-serif", heading: "Arial, sans-serif" }, spacing: { section: "5rem" }, radius: { card: "1.25rem" } },
  minimal: { colors: { primary: "#222222", background: "#FFFFFF", surface: "#F5F5F5", text: "#171717", muted: "#666666", border: "#DDDDDD" }, fonts: { body: "Arial, sans-serif", heading: "Arial, sans-serif" }, spacing: { section: "4rem" }, radius: { card: "0.5rem" } },
  studio: { colors: { primary: "#2E6BFF", background: "#0B0B0F", surface: "#171923", text: "#F7F8FA", muted: "#A7ADBA", border: "#303544" }, fonts: { body: "Arial, sans-serif", heading: "Arial, sans-serif" }, spacing: { section: "5rem" }, radius: { card: "1rem" } },
};
const quoted = '"(?:\\\\.|[^"\\\\])*"';
function str(raw, line) { try { const v = JSON.parse(raw); if (typeof v !== "string") throw 0; return v; } catch { throw new WebSourceError(`Line ${line}: invalid quoted string.`); } }
function match(line, pattern) { return line.match(new RegExp(pattern, "i")); }
export function parseWebSource(source) {
  if (typeof source !== "string") throw new TypeError("PRIMORA website source must be text.");
  if (source.length > 50000) throw new WebSourceError("Website source exceeds the 50,000-character limit.");
  const lines = source.split(/\r?\n/).map((raw,i)=>({line:i+1,text:raw.trim()})).filter(x=>x.text && !x.text.startsWith("#"));
  if (!lines.length || !/^site\s/.test(lines[0].text)) throw new WebSourceError('Line 1: a website project must begin with site "Your brand".');
  let i=0;
  function parseBlock(context, depth=0) {
    if (depth>24) throw new WebSourceError("Website blocks are nested too deeply (24 limit).");
    const out=[];
    while(i<lines.length) {
      const {line,text}=lines[i], word=text.split(/\s+/)[0].toLowerCase();
      if(word==="end") break;
      i++;
      let n=null, m;
      if(word==="site" && context==="root") {
        m=match(text,`^site\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write site "Brand name".`);
        n={kind:"Site",name:str(m[1],line),children:parseBlock("site",depth+1)};
      } else if(word==="theme" && context==="site") {
        m=match(text,`^theme\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write theme "streetwear".`);
        const preset=str(m[1],line).toLowerCase(); if(!presets[preset]) throw new WebSourceError(`Line ${line}: unknown theme '${preset}'.`);
        const children=parseBlock("theme",depth+1), tokens=structuredClone(presets[preset]);
        for(const c of children){if(c.kind!=="Color") throw new WebSourceError(`Line ${c.line}: only color tokens are allowed inside theme.`);tokens.colors[c.name]=c.value;}
        n={kind:"Theme",preset,tokens,children:[]};
      } else if(word==="page" && context==="site") {
        m=match(text,`^page\\s+(${quoted})\\s+at\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write page "Home" at "/".`);
        const route=str(m[2],line); if(!route.startsWith("/") || route.startsWith("//")) throw new WebSourceError(`Line ${line}: page route must start with one slash.`);
        n={kind:"Page",title:str(m[1],line),route,children:parseBlock("page",depth+1)};
      } else if(word==="section" && ["page","section"].includes(context)) {
        m=match(text,`^section\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write section "Hero".`);
        n={kind:"Section",label:str(m[1],line),children:parseBlock("section",depth+1)};
      } else if(word==="container" && ["page","section","card"].includes(context)) {
        m=match(text,"^container(?:\\s+(narrow|standard|wide|full))?$"); if(!m) throw new WebSourceError(`Line ${line}: invalid container width.`);
        n={kind:"Container",width:(m[1]||"standard").toLowerCase(),children:parseBlock("container",depth+1)};
      } else if(word==="grid" && ["page","section","container"].includes(context)) {
        m=match(text,"^grid(?:\\s+min\\s+([0-9]+(?:\\.[0-9]+)?(?:px|rem)))?$"); if(!m) throw new WebSourceError(`Line ${line}: write grid or grid min 16rem.`);
        n={kind:"Grid",minItemWidth:m[1]||"16rem",gap:"1.25rem",children:parseBlock("grid",depth+1)};
      } else if(word==="card" && ["grid","section","container"].includes(context)) {
        m=match(text,`^card\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write card "Product name".`);
        n={kind:"Card",title:str(m[1],line),children:parseBlock("card",depth+1)};
      } else if(word==="header" && context==="page") {
        m=match(text,`^header\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write header "Brand name".`);
        n={kind:"Header",brand:str(m[1],line),children:parseBlock("header",depth+1)};
      } else if(word==="nav" && context==="header") {
        m=match(text,`^nav(?:\\s+(${quoted}))?$`); if(!m) throw new WebSourceError(`Line ${line}: invalid nav declaration.`);
        n={kind:"Navigation",label:m[1]?str(m[1],line):"Main navigation",children:parseBlock("nav",depth+1)};
      } else if(word==="footer" && context==="page" && text.toLowerCase()==="footer") {
        n={kind:"Footer",children:parseBlock("footer",depth+1)};
      } else if(word==="color" && context==="theme") {
        m=match(text,`^color\\s+([A-Za-z][A-Za-z0-9]*)\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write color primary "#D6FF3F".`);
        const token=m[1], value=str(m[2],line);
        if(!["primary","background","surface","text","muted","border"].includes(token)) throw new WebSourceError(`Line ${line}: unknown color token '${token}'.`);
        if(!/^#[0-9a-f]{6}$/i.test(value)) throw new WebSourceError(`Line ${line}: color values must use #RRGGBB format.`);
        n={kind:"Color",name:token,value,line};
); if(!m) throw new WebSourceError(`Line ${line}: write description "A concise page summary."`);
        n={kind:"PageDescription",text:str(m[1],line),line};
      } else if(word==="canonical" && context==="page") {
        m=match(text,`^canonical\\s+(${quoted})// Native PRIMORA website source parser. Emits WebsiteProgram AST v2.
export class WebSourceError extends Error {}
const presets = {
  streetwear: { colors: { primary: "#D6FF3F", background: "#10110E", surface: "#1B1D18", text: "#F5F5EF", muted: "#B4B8AA", border: "#34382D" }, fonts: { body: "Arial, sans-serif", heading: "Arial, sans-serif" }, spacing: { section: "5rem" }, radius: { card: "1.25rem" } },
  minimal: { colors: { primary: "#222222", background: "#FFFFFF", surface: "#F5F5F5", text: "#171717", muted: "#666666", border: "#DDDDDD" }, fonts: { body: "Arial, sans-serif", heading: "Arial, sans-serif" }, spacing: { section: "4rem" }, radius: { card: "0.5rem" } },
  studio: { colors: { primary: "#2E6BFF", background: "#0B0B0F", surface: "#171923", text: "#F7F8FA", muted: "#A7ADBA", border: "#303544" }, fonts: { body: "Arial, sans-serif", heading: "Arial, sans-serif" }, spacing: { section: "5rem" }, radius: { card: "1rem" } },
};
const quoted = '"(?:\\\\.|[^"\\\\])*"';
function str(raw, line) { try { const v = JSON.parse(raw); if (typeof v !== "string") throw 0; return v; } catch { throw new WebSourceError(`Line ${line}: invalid quoted string.`); } }
function match(line, pattern) { return line.match(new RegExp(pattern, "i")); }
export function parseWebSource(source) {
  if (typeof source !== "string") throw new TypeError("PRIMORA website source must be text.");
  if (source.length > 50000) throw new WebSourceError("Website source exceeds the 50,000-character limit.");
  const lines = source.split(/\r?\n/).map((raw,i)=>({line:i+1,text:raw.trim()})).filter(x=>x.text && !x.text.startsWith("#"));
  if (!lines.length || !/^site\s/.test(lines[0].text)) throw new WebSourceError('Line 1: a website project must begin with site "Your brand".');
  let i=0;
  function parseBlock(context, depth=0) {
    if (depth>24) throw new WebSourceError("Website blocks are nested too deeply (24 limit).");
    const out=[];
    while(i<lines.length) {
      const {line,text}=lines[i], word=text.split(/\s+/)[0].toLowerCase();
      if(word==="end") break;
      i++;
      let n=null, m;
      if(word==="site" && context==="root") {
        m=match(text,`^site\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write site "Brand name".`);
        n={kind:"Site",name:str(m[1],line),children:parseBlock("site",depth+1)};
      } else if(word==="theme" && context==="site") {
        m=match(text,`^theme\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write theme "streetwear".`);
        const preset=str(m[1],line).toLowerCase(); if(!presets[preset]) throw new WebSourceError(`Line ${line}: unknown theme '${preset}'.`);
        const children=parseBlock("theme",depth+1), tokens=structuredClone(presets[preset]);
        for(const c of children){if(c.kind!=="Color") throw new WebSourceError(`Line ${c.line}: only color tokens are allowed inside theme.`);tokens.colors[c.name]=c.value;}
        n={kind:"Theme",preset,tokens,children:[]};
      } else if(word==="page" && context==="site") {
        m=match(text,`^page\\s+(${quoted})\\s+at\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write page "Home" at "/".`);
        const route=str(m[2],line); if(!route.startsWith("/") || route.startsWith("//")) throw new WebSourceError(`Line ${line}: page route must start with one slash.`);
        n={kind:"Page",title:str(m[1],line),route,children:parseBlock("page",depth+1)};
      } else if(word==="section" && ["page","section"].includes(context)) {
        m=match(text,`^section\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write section "Hero".`);
        n={kind:"Section",label:str(m[1],line),children:parseBlock("section",depth+1)};
      } else if(word==="container" && ["page","section","card"].includes(context)) {
        m=match(text,"^container(?:\\s+(narrow|standard|wide|full))?$"); if(!m) throw new WebSourceError(`Line ${line}: invalid container width.`);
        n={kind:"Container",width:(m[1]||"standard").toLowerCase(),children:parseBlock("container",depth+1)};
      } else if(word==="grid" && ["page","section","container"].includes(context)) {
        m=match(text,"^grid(?:\\s+min\\s+([0-9]+(?:\\.[0-9]+)?(?:px|rem)))?$"); if(!m) throw new WebSourceError(`Line ${line}: write grid or grid min 16rem.`);
        n={kind:"Grid",minItemWidth:m[1]||"16rem",gap:"1.25rem",children:parseBlock("grid",depth+1)};
      } else if(word==="card" && ["grid","section","container"].includes(context)) {
        m=match(text,`^card\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write card "Product name".`);
        n={kind:"Card",title:str(m[1],line),children:parseBlock("card",depth+1)};
      } else if(word==="header" && context==="page") {
        m=match(text,`^header\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write header "Brand name".`);
        n={kind:"Header",brand:str(m[1],line),children:parseBlock("header",depth+1)};
      } else if(word==="nav" && context==="header") {
        m=match(text,`^nav(?:\\s+(${quoted}))?$`); if(!m) throw new WebSourceError(`Line ${line}: invalid nav declaration.`);
        n={kind:"Navigation",label:m[1]?str(m[1],line):"Main navigation",children:parseBlock("nav",depth+1)};
      } else if(word==="footer" && context==="page" && text.toLowerCase()==="footer") {
        n={kind:"Footer",children:parseBlock("footer",depth+1)};
      } else if(word==="color" && context==="theme") {
        m=match(text,`^color\\s+([A-Za-z][A-Za-z0-9]*)\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write color primary "#D6FF3F".`);
        const token=m[1], value=str(m[2],line);
        if(!["primary","background","surface","text","muted","border"].includes(token)) throw new WebSourceError(`Line ${line}: unknown color token '${token}'.`);
        if(!/^#[0-9a-f]{6}$/i.test(value)) throw new WebSourceError(`Line ${line}: color values must use #RRGGBB format.`);
        n={kind:"Color",name:token,value,line};
); if(!m) throw new WebSourceError(`Line ${line}: write canonical "https://example.com/page".`);
        const url=str(m[1],line); if(!/^https?:\\/\\/[^/\\s]+(?:\\/[^\\s]*)?$/i.test(url)) throw new WebSourceError(`Line ${line}: canonical must be an absolute HTTP(S) URL.`);
        n={kind:"PageCanonical",url,line};
      } else if(word==="heading" && !["root","site","theme","header","nav","footer"].includes(context)) {
        m=match(text,`^heading\\s+([1-6])\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write heading 1 "Welcome".`);
        n={kind:"Heading",level:Number(m[1]),text:str(m[2],line),line};
      } else if(word==="text" && !["root","site","theme"].includes(context)) {
        m=match(text,`^text\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write text "Your paragraph".`);
        n={kind:"Text",text:str(m[1],line),line};
      } else if(["link","button"].includes(word) && !["root","site","theme","header","nav","footer"].includes(context)) {
        m=match(text,`^${word}\\s+(${quoted})\\s+to\\s+(${quoted})(?:\\s+(primary|secondary|text))?$`); if(!m) throw new WebSourceError(`Line ${line}: invalid ${word} declaration.`);
        n={kind:word==="button"?"Button":"Link",label:str(m[1],line),to:str(m[2],line),line};
        if(word==="button") n.variant=(m[3]||"primary").toLowerCase();
      } else if(word==="link" && ["nav","footer"].includes(context)) {
        m=match(text,`^link\\s+(${quoted})\\s+to\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: invalid navigation link.`);
        n={kind:"Link",label:str(m[1],line),to:str(m[2],line),line};
      } else if(word==="image" && !["root","site","theme","header","nav","footer"].includes(context)) {
        m=match(text,`^image\\s+([A-Za-z][A-Za-z0-9_-]*)\\s+alt\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write image asset_id alt "Description".`);
        n={kind:"Image",asset:m[1],alt:str(m[2],line),decorative:false,line};
      } else throw new WebSourceError(`Line ${line}: unknown or misplaced website instruction '${text}'.`);
      if(["Site","Theme","Page","Section","Container","Grid","Card","Header","Navigation","Footer"].includes(n.kind)) {
        if(i>=lines.length || lines[i].text.toLowerCase()!=="end") throw new WebSourceError(`Line ${line}: this '${word}' block needs 'end'.`);
        i++;
      }
      if(["Site","Theme","Page","Section","Container","Grid","Card","Header","Navigation","Footer"].includes(n.kind)) n.line=line;
      out.push(n);
    }
    return out;
  }
  const root=parseBlock("root");
  if(i!==lines.length || root.length!==1 || root[0].kind!=="Site") throw new WebSourceError("A website source must contain exactly one site block.");
  const site=root[0], pages=site.children.filter(x=>x.kind==="Page"), themes=site.children.filter(x=>x.kind==="Theme");
  if(themes.length>1) throw new WebSourceError("A site may define only one theme block.");
  if(pages.length<1 || pages.length>100) throw new WebSourceError("A site must define between 1 and 100 pages.");
  const routes=pages.map(p=>p.route);
  for(const page of pages) if(page.route!=="/" && !/^\/[a-z0-9]+(?:-[a-z0-9]+)*(?:\/[a-z0-9]+(?:-[a-z0-9]+)*)*$/.test(page.route)) throw new WebSourceError(`Line ${page.line}: route must use lowercase URL-safe path segments, e.g. /about-us.`);
  if(new Set(routes).size!==routes.length) throw new WebSourceError("Page routes must be unique.");
  function validateTargets(nodes){for(const node of nodes){if(["Link","Button"].includes(node.kind) && !routes.includes(node.to)) throw new WebSourceError(`Line ${node.line}: link target '${node.to}' does not match a page route.`);validateTargets(node.children||[]);}}
  for(const page of pages) validateTargets(page.children);
  return {kind:"WebsiteProgram",version:"2",body:site};
}
export function websiteAstToIR(ast) {
  if(ast?.kind!=="WebsiteProgram" || ast.version!=="2") throw new WebSourceError("Expected PRIMORA website AST version 2.");
  const site=ast.body, themes=site.children.filter(x=>x.kind==="Theme"), pages=site.children.filter(x=>x.kind==="Page");
  const theme=themes[0]?.tokens || presets.minimal;
  function clean(n){const out={};for(const [k,v] of Object.entries(n)){if(["line","preset","tokens"].includes(k))continue;if(k==="children")out.children=v.filter(c=>c.kind!=="Color").map(clean);else out[k]=v;}return out;}
  return {kind:"WebSite",version:"1",site:{name:site.name,basePath:"/",defaultLocale:"en",theme,pages:pages.map(p=>({route:p.route,title:p.title+" | "+site.name,description:p.children.find(b=>b.kind==="PageDescription")?.text||p.children.find(b=>b.kind==="Text")?.text||"",...(p.children.some(b=>b.kind==="PageCanonical")?{canonicalUrl:p.children.find(b=>b.kind==="PageCanonical").url}:{}),blocks:p.children.filter(b=>!["PageDescription","PageCanonical"].includes(b.kind)).map(clean)}))}};
}
