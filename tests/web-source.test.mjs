import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { parseWebSource, websiteAstToIR } from "../web/web-source.mjs";
import { validateWebIR } from "../web/web-ir.mjs";

const source = await readFile(new URL("./fixtures/sole-district.pri", import.meta.url), "utf8");
test("JavaScript website parser emits AST v2 and lowers to valid Web IR", () => {
  const ast = parseWebSource(source);
  assert.equal(ast.kind, "WebsiteProgram");
  assert.equal(ast.version, "2");
  const ir = websiteAstToIR(ast);
  assert.equal(validateWebIR(ir).site.name, "SOLE DISTRICT");
  assert.deepEqual(ir.site.pages.map(page => page.route), ["/", "/shop", "/contact"]);
});
test("JavaScript website parser rejects unclosed blocks", () => {
  assert.throws(() => parseWebSource('site "Broken"\n page "Home" at "/"\n heading 1 "Hello"\nend'), /needs 'end'/);
});

test("JavaScript parser rejects duplicate routes and unsafe paths", () => {
  assert.throws(() => parseWebSource('site "X"\n page "A" at "/"\n end\n page "B" at "/"\n end\nend'), /routes must be unique/);
  assert.throws(() => parseWebSource('site "X"\n page "A" at "/../admin"\n end\nend'), /URL-safe/);
});
test("JavaScript parser rejects dangling links and invalid theme tokens", () => {
  assert.throws(() => parseWebSource('site "X"\n page "A" at "/"\n button "Go" to "/missing"\n end\nend'), /does not match a page route/);
  assert.throws(() => parseWebSource('site "X"\n theme "minimal"\n color neon "#FFFFFF"\n end\n page "A" at "/"\n end\nend'), /unknown color token/);
  assert.throws(() => parseWebSource('site "X"\n theme "minimal"\n color primary "red"\n end\n page "A" at "/"\n end\nend'), /#RRGGBB/);
});

test("page metadata lowers to SEO fields and is not rendered as content", () => {
  const ast=parseWebSource('site "Meta"\n page "Home" at "/"\n description "A clear summary."\n canonical "https://example.com/"\n heading 1 "Hello"\n end\nend');
  const page=websiteAstToIR(ast).site.pages[0];
  assert.equal(page.description,"A clear summary.");
  assert.equal(page.canonicalUrl,"https://example.com/");
  assert.deepEqual(page.blocks.map(x=>x.kind),["Heading"]);
});
test("canonical metadata must be absolute HTTP(S)", () => {
  assert.throws(()=>parseWebSource('site "Meta"\n page "Home" at "/"\n canonical "/home"\n end\nend'),/absolute HTTP/);
});

test("parameterized components expand into Web IR", () => {
  const source = `site "Component Shop"
    component "StoreHeader" (brand, shop_route)
        header "{{brand}}"
            nav
                link "Shop" to "{{shop_route}}"
            end
        end
    end
    page "Home" at "/"
        use "StoreHeader" brand "SOLE DISTRICT" shop_route "/shop"
        heading 1 "Welcome"
    end
    page "Shop" at "/shop"
        heading 1 "Shoes"
    end
  end`;
  const doc=websiteAstToIR(parseWebSource(source));
  const header=doc.site.pages[0].blocks[0];
  assert.equal(header.kind,"Header");
  assert.equal(header.brand,"SOLE DISTRICT");
  assert.equal(header.children[0].children[0].to,"/shop");
});
test("component properties must match the declared signature", () => {
  const source = `site "X"
    component "Greeting" (name)
        heading 1 "Hello {{name}}"
    end
    page "Home" at "/"
        use "Greeting" wrong "World"
    end
  end`;
  assert.throws(()=>parseWebSource(source),/properties mismatch/);
});
test("unknown components and unresolved placeholders are rejected", () => {
  assert.throws(()=>parseWebSource('site "X"\n page "Home" at "/"\n use "Missing"\n end\nend'),/unknown component/);
  const source = `site "X"
    component "Greeting" (name)
        heading 1 "Hello {{missing}}"
    end
    page "Home" at "/"
        use "Greeting" name "World"
    end
  end`;
  assert.throws(()=>websiteAstToIR(parseWebSource(source)),/missing component property/);
});

test("expanded components cannot introduce dangling internal routes", () => {
  const source = `site "X"
    component "BadFooter" (target)
        footer
            link "Broken" to "{{target}}"
        end
    end
    page "Home" at "/"
        use "BadFooter" target "/missing"
    end
  end`;
  assert.throws(()=>websiteAstToIR(parseWebSource(source)),/component-expanded link target/);
});

test("typed component properties validate text, number, boolean and route values", () => {
  const valid = `site "Typed"
    component "Info" (label: text, amount: number, active: boolean, target: route)
      card "{{label}}"
        text "{{amount}} {{active}}"
        link "Open" to "{{target}}"
      end
    end
    page "Home" at "/"
      use "Info" label "Orders" amount "12.5" active "true" target "/"
    end
  end`;
  const block=websiteAstToIR(parseWebSource(valid)).site.pages[0].blocks[0];
  assert.equal(block.title,"Orders");
  assert.equal(block.children[0].text,"12.5 true");
  for(const [from,to,pattern] of [["amount \"12.5\"","amount \"twelve\"","number"],["active \"true\"","active \"yes\"","boolean"],["target \"/\"","target \"//evil.example\"","route"]]){
    assert.throws(()=>parseWebSource(valid.replace(from,to)),new RegExp("valid "+pattern));
  }
});


test("component slots inject custom child content into reusable layouts", () => {
  const source = "site \"Slots\"\ncomponent \"FeatureCard\" (title: text)\ncard \"{{title}}\"\nslot \"body\"\nend\nend\npage \"Home\" at \"/\"\nuse \"FeatureCard\" title \"Why PRIMORA\"\nfill \"body\"\nheading 2 \"Built for creators\"\ntext \"Write once and reuse.\"\nend\nend\nend\nend";
  const blocks=websiteAstToIR(parseWebSource(source)).site.pages[0].blocks;
  assert.equal(blocks[0].title,"Why PRIMORA");
  assert.deepEqual(blocks[0].children.map(x=>x.kind),["Heading","Text"]);
  assert.equal(blocks[0].children[1].text,"Write once and reuse.");
});
test("component slots reject duplicate and unknown fills", () => {
  const source = "site \"Slots\"\ncomponent \"Panel\"\nslot \"body\"\nend\npage \"Home\" at \"/\"\nuse \"Panel\"\nfill \"body\"\ntext \"One\"\nend\nfill \"body\"\ntext \"Two\"\nend\nend\nend\nend";
  assert.throws(()=>parseWebSource(source),/duplicate slot fill/);
  assert.throws(()=>parseWebSource(source.replace('fill "body"','fill "missing"')),/has no slot/);
});
test("slot declarations outside components are rejected", () => {
  const source = "site \"Slots\"\npage \"Home\" at \"/\"\nslot \"body\"\nend\nend";
  assert.throws(()=>parseWebSource(source),/only be declared inside components/);
});

test("nested component composition passes parent properties into child components",()=>{
  const source = [
    'site "Nested"',
    'component "Badge" (label: text)',
    '  text "{{label}}"' ,
    'end',
    'component "ProductCard" (name: text)',
    '  card "{{name}}"' ,
    '    use "Badge" label "{{name}}"' ,
    '  end',
    'end',
    'page "Home" at "/"',
    '  use "ProductCard" name "Trail Runner"' ,
    'end',
    'end',
    'end'
  ].join("\n");
  const block=websiteAstToIR(parseWebSource(source)).site.pages[0].blocks[0];
  assert.equal(block.children[0].text,"Trail Runner");
});
