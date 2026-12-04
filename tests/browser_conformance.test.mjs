import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { execute, PrimoraError } from "../web/engine.mjs";
const cases=JSON.parse(await readFile(new URL("./conformance/cases.json",import.meta.url),"utf8"));
test("shared PRIMORA v0.1 conformance corpus",()=>{
  for(const c of cases){
    if(c.error)assert.throws(()=>execute(c.source,c.inputs??[]),PrimoraError,c.name);
    else {const result=execute(c.source,c.inputs??[]);assert.deepEqual(result.output,c.output??[],c.name);for(const [k,v] of Object.entries(c.variables??{}))assert.equal(result.variables[k],v,c.name);}
  }
});
