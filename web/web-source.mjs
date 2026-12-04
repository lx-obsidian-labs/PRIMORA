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
      } else if(word==="component" && context==="site") {
        m=match(text,`^component\\s+(${quoted})(?:\\s*\\(([^)]*)\\))?$`); if(!m) throw new WebSourceError(`Line ${line}: write component SiteHeader (brand, shop_route).`);
        const name=str(m[1],line), rawParams=(m[2]||"").split(",").map(x=>x.trim()).filter(Boolean);
        const params=rawParams.map(part=>{const bits=part.split(":").map(x=>x.trim());if(bits.length>2)throw new WebSourceError("Line "+line+": property syntax is name or name: text|number|boolean|route.");const type=(bits[1]||"text").toLowerCase();if(!["text","number","boolean","route"].includes(type))throw new WebSourceError("Line "+line+": unknown property type "+type+".");return {name:bits[0],type};});
        if(!/^[A-Za-z][A-Za-z0-9_-]{0,63}$/.test(name) || params.length>20 || params.some(x=>!/^[A-Za-z][A-Za-z0-9_]*$/.test(x.name)) || new Set(params.map(x=>x.name)).size!==params.length) throw new WebSourceError("Line "+line+": component name or parameter list is invalid.");
        n={kind:"ComponentDefinition",name,parameters:params,children:parseBlock("component",depth+1)};
      } else if(word==="page" && context==="site") {
        m=match(text,`^page\\s+(${quoted})\\s+at\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write page "Home" at "/".`);
        const route=str(m[2],line); if(!route.startsWith("/") || route.startsWith("//")) throw new WebSourceError(`Line ${line}: page route must start with one slash.`);
        n={kind:"Page",title:str(m[1],line),route,children:parseBlock("page",depth+1)};
      } else if(word==="section" && ["page","section","component","slot_fill"].includes(context)) {
        m=match(text,`^section\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write section "Hero".`);
        n={kind:"Section",label:str(m[1],line),children:parseBlock("section",depth+1)};
      } else if(word==="container" && ["page","section","card","component","slot_fill"].includes(context)) {
        m=match(text,"^container(?:\\s+(narrow|standard|wide|full))?$"); if(!m) throw new WebSourceError(`Line ${line}: invalid container width.`);
        n={kind:"Container",width:(m[1]||"standard").toLowerCase(),children:parseBlock("container",depth+1)};
      } else if(word==="grid" && ["page","section","container","component","slot_fill"].includes(context)) {
        m=match(text,"^grid(?:\\s+min\\s+([0-9]+(?:\.[0-9]+)?(?:px|rem)))?$"); if(!m) throw new WebSourceError(`Line ${line}: write grid or grid min 16rem.`);
        n={kind:"Grid",minItemWidth:m[1]||"16rem",gap:"1.25rem",children:parseBlock("grid",depth+1)};
      } else if(word==="card" && ["grid","section","container","component","slot_fill"].includes(context)) {
        m=match(text,`^card\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write card "Product name".`);
        n={kind:"Card",title:str(m[1],line),children:parseBlock("card",depth+1)};
      } else if(word==="header" && ["page","component","slot_fill"].includes(context)) {
        m=match(text,`^header\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write header "Brand name".`);
        n={kind:"Header",brand:str(m[1],line),children:parseBlock("header",depth+1)};
      } else if(word==="nav" && context==="header") {
        m=match(text,`^nav(?:\\s+(${quoted}))?$`); if(!m) throw new WebSourceError(`Line ${line}: invalid nav declaration.`);
        n={kind:"Navigation",label:m[1]?str(m[1],line):"Main navigation",children:parseBlock("nav",depth+1)};
      } else if(word==="footer" && ["page","component","slot_fill"].includes(context) && text.toLowerCase()==="footer") {
        n={kind:"Footer",children:parseBlock("footer",depth+1)};
      } else if(word==="slot" && ["page","component","section","container","grid","card"].includes(context)) {
        m=match(text,"^slot\\s+("+quoted+")$");if(!m)throw new WebSourceError("Line "+line+": write slot \"content\".");
        const name=str(m[1],line);if(!/^[A-Za-z][A-Za-z0-9_-]{0,63}$/.test(name))throw new WebSourceError("Line "+line+": slot names must be simple identifiers.");
        n={kind:"ComponentSlot",name,line};
      } else if(word==="fill" && context==="component_use") {
        m=match(text,"^fill\\s+("+quoted+")$");if(!m)throw new WebSourceError("Line "+line+": write fill \"content\".");
        const name=str(m[1],line),children=parseBlock("slot_fill",depth+1);
        if(i>=lines.length||lines[i].text.toLowerCase()!=="end")throw new WebSourceError("Line "+line+": fill block needs end.");i++;
        n={kind:"ComponentFill",name,children,line};
      } else if(word==="use" && ["page","component","slot_fill","section","container","grid","card"].includes(context)) {
        m=match(text,`^use\\s+(${quoted})`); if(!m) throw new WebSourceError(`Line ${line}: write use ComponentName property value.`);
        const name=str(m[1],line), props={}; let pos=m[0].length;
        while(pos<text.length){const prop=match(text.slice(pos),`^\\s+([A-Za-z][A-Za-z0-9_]*)\\s+(${quoted})`);if(!prop)throw new WebSourceError(`Line ${line}: invalid component property assignment.`);if(Object.hasOwn(props,prop[1]))throw new WebSourceError(`Line ${line}: duplicate component property ${prop[1]}.`);props[prop[1]]=str(prop[2],line);pos+=prop[0].length;}
        let children=[];
        if(i<lines.length&&/^fill\s/i.test(lines[i].text)){children=parseBlock("component_use",depth+1);if(i>=lines.length||lines[i].text.toLowerCase()!=="end")throw new WebSourceError("Line "+line+": component use with fills needs end.");i++;}
        n={kind:"ComponentUse",name,props,children,line};
      } else if(word==="color" && context==="theme") {
        m=match(text,`^color\\s+([A-Za-z][A-Za-z0-9]*)\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write color primary "#D6FF3F".`);
        const token=m[1], value=str(m[2],line);
        if(!["primary","background","surface","text","muted","border"].includes(token)) throw new WebSourceError(`Line ${line}: unknown color token '${token}'.`);
        if(!/^#[0-9a-f]{6}$/i.test(value)) throw new WebSourceError(`Line ${line}: color values must use #RRGGBB format.`);
        n={kind:"Color",name:token,value,line};
      } else if(word==="description" && context==="page") {
        m=match(text,`^description\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write description "A concise page summary."`);
        n={kind:"PageDescription",text:str(m[1],line),line};
      } else if(word==="canonical" && context==="page") {
        m=match(text,`^canonical\\s+(${quoted})$`); if(!m) throw new WebSourceError(`Line ${line}: write canonical "https://example.com/page".`);
        const url=str(m[1],line); if(!/^https?:\/\/[^/\s]+(?:\/[^\s]*)?$/i.test(url)) throw new WebSourceError(`Line ${line}: canonical must be an absolute HTTP(S) URL.`);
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
      if(["Site","Theme","Page","ComponentDefinition","Section","Container","Grid","Card","Header","Navigation","Footer"].includes(n.kind)) {
        if(i>=lines.length || lines[i].text.toLowerCase()!=="end") throw new WebSourceError(`Line ${line}: this '${word}' block needs 'end'.`);
        i++;
      }
      if(["Site","Theme","Page","ComponentDefinition","Section","Container","Grid","Card","Header","Navigation","Footer"].includes(n.kind)) n.line=line;
      out.push(n);
    }
    return out;
  }
  const root=parseBlock("root");
  if(i!==lines.length || root.length!==1 || root[0].kind!=="Site") throw new WebSourceError("A website source must contain exactly one site block.");
  const site=root[0], pages=site.children.filter(x=>x.kind==="Page"), themes=site.children.filter(x=>x.kind==="Theme"), components=site.children.filter(x=>x.kind==="ComponentDefinition");
  const names=components.map(x=>x.name); if(new Set(names).size!==names.length) throw new WebSourceError("Component names must be unique.");
  const componentMap=new Map(components.map(x=>[x.name,x]));
  for(const page of pages) for(const use of page.children.filter(x=>x.kind==="ComponentUse")) {
    const definition=componentMap.get(use.name); if(!definition) throw new WebSourceError(`Line ${use.line}: unknown component ${use.name}.`);
    const signature=new Map(definition.parameters.map(p=>[p.name,p.type])), expected=new Set(signature.keys()), supplied=new Set(Object.keys(use.props));
    if(expected.size!==supplied.size || [...expected].some(x=>!supplied.has(x))) {const missing=[...expected].filter(x=>!supplied.has(x)),extra=[...supplied].filter(x=>!expected.has(x));throw new WebSourceError("Line "+use.line+": component "+use.name+" properties mismatch; missing="+missing+", unknown="+extra+".");}
    for(const [key,value] of Object.entries(use.props)){const type=signature.get(key),valid=type==="text"||(type==="number"&&/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?$/.test(value))||(type==="boolean"&&["true","false"].includes(value))||(type==="route"&&value.startsWith("/")&&!value.startsWith("//"));if(!valid)throw new WebSourceError("Line "+use.line+": property "+key+" must be a valid "+type+" value.");if(value.length>1000)throw new WebSourceError("Line "+use.line+": component properties are limited to 1000 characters.");}
  }
  function collectSlots(nodes,found=[]){for(const node of nodes){if(node.kind==="ComponentSlot")found.push(node.name);collectSlots(node.children||[],found);}return found;}
  for(const definition of components){const declared=collectSlots(definition.children);if(new Set(declared).size!==declared.length)throw new WebSourceError("Component "+definition.name+" declares duplicate slots.");}
  for(const page of pages)if(collectSlots(page.children).length)throw new WebSourceError("Line "+page.line+": slots may only be declared inside components.");
  for(const page of pages)for(const use of page.children.filter(x=>x.kind==="ComponentUse")){const declared=new Set(collectSlots(componentMap.get(use.name).children)),fills=use.children.map(x=>x.name);if(new Set(fills).size!==fills.length)throw new WebSourceError("Line "+use.line+": duplicate slot fill.");const unknown=fills.filter(x=>!declared.has(x));if(unknown.length)throw new WebSourceError("Line "+use.line+": component "+use.name+" has no slot(s) "+unknown+".");}
  if(themes.length>1) throw new WebSourceError("A site may define only one theme block.");
  if(pages.length<1 || pages.length>100) throw new WebSourceError("A site must define between 1 and 100 pages.");
  const routes=pages.map(p=>p.route);
  for(const page of pages) if(page.route!=="/" && !/^\/[a-z0-9]+(?:-[a-z0-9]+)*(?:\/[a-z0-9]+(?:-[a-z0-9]+)*)*$/.test(page.route)) throw new WebSourceError(`Line ${page.line}: route must use lowercase URL-safe path segments, e.g. /about-us.`);
  if(new Set(routes).size!==routes.length) throw new WebSourceError("Page routes must be unique.");
  function validateTargets(nodes){for(const node of nodes){if(["Link","Button"].includes(node.kind) && node.to.startsWith("/") && !routes.includes(node.to)) throw new WebSourceError(`Line ${node.line}: link target '${node.to}' does not match a page route.`);validateTargets(node.children||[]);}}
  for(const page of pages) validateTargets(page.children);
  return {kind:"WebsiteProgram",version:"2",body:site};
}
export function websiteAstToIR(ast) {
  if(ast?.kind!=="WebsiteProgram" || ast.version!=="2") throw new WebSourceError("Expected PRIMORA website AST version 2.");
  const site=ast.body, themes=site.children.filter(x=>x.kind==="Theme"), pages=site.children.filter(x=>x.kind==="Page");
  const theme=themes[0]?.tokens || presets.minimal;
  const components=new Map(site.children.filter(x=>x.kind==="ComponentDefinition").map(x=>[x.name,x]));
  const routes=new Set(pages.map(x=>x.route));
  function expand(nodes,depth=0,stack=[]){
    if(depth>16) throw new WebSourceError("Component expansion exceeds 16 levels.");
    const output=[];
    for(const node of nodes){
      if(node.kind!=="ComponentUse"){const copy={...node};if(node.children)copy.children=expand(node.children,depth,stack);output.push(copy);continue;}
      if(stack.includes(node.name))throw new WebSourceError("Component cycle detected: "+[...stack,node.name].join(" -> ")+".");
      const definition=components.get(node.name); if(!definition) throw new WebSourceError(`Line ${node.line}: unknown component ${node.name}.`);
      const props=node.props;
      if(Object.values(props).some(v=>typeof v!=="string"||v.length>1000)) throw new WebSourceError(`Line ${node.line}: component properties must be text of at most 1000 characters.`);
      function substitute(value){
        if(typeof value==="string") return value.replace(/\{\{([A-Za-z][A-Za-z0-9_]*)\}\}/g,(_,key)=>{if(!Object.hasOwn(props,key))throw new WebSourceError(`Line ${node.line}: missing component property ${key}.`);return props[key];});
        if(Array.isArray(value)) return value.map(substitute);
        if(value&&typeof value==="object") return Object.fromEntries(Object.entries(value).map(([k,v])=>[k,substitute(v)]));
        return value;
      }
      const fills=new Map(node.children.map(fill=>[fill.name,fill.children]));
      function inject(child){if(child.kind==="ComponentSlot")return (fills.get(child.name)||[]).map(substitute);const copy={...child};if(child.children)copy.children=child.children.flatMap(inject);return [substitute(copy)];}
      output.push(...expand(definition.children.flatMap(inject),depth+1,[...stack,node.name]));
    }
    for(const item of output) if(["Link","Button"].includes(item.kind) && item.to.startsWith("/") && !routes.has(item.to)) throw new WebSourceError("Line "+(item.line||1)+": component-expanded link target "+item.to+" does not match a page route.");
    return output;
  }
  function clean(n){const out={};for(const [k,v] of Object.entries(n)){if(["line","preset","tokens"].includes(k))continue;if(k==="children")out.children=v.filter(c=>c.kind!=="Color").map(clean);else out[k]=v;}return out;}
  return {kind:"WebSite",version:"1",site:{name:site.name,basePath:"/",defaultLocale:"en",theme,pages:pages.map(p=>({route:p.route,title:p.title+" | "+site.name,description:p.children.find(b=>b.kind==="PageDescription")?.text||p.children.find(b=>b.kind==="Text")?.text||"",...(p.children.some(b=>b.kind==="PageCanonical")?{canonicalUrl:p.children.find(b=>b.kind==="PageCanonical").url}:{}),blocks:expand(p.children.filter(b=>!["PageDescription","PageCanonical"].includes(b.kind))).map(clean)}))}};
}
