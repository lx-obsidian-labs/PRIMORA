const PRECEDENCE={or:1,and:2,"==":3,"!=":3,">":3,">=":3,"<":3,"<=":3,"+":4,"-":4,"*":5,"/":5,"//":5,"%":5};
export class PrimoraError extends Error {}
function tokens(source){
  if(source.length>50000) throw new PrimoraError("Program too long (50,000 character limit).");
  const out=[];let i=0;
  while(i<source.length){
    if(/\s/.test(source[i])){i++;continue;}
    const rest=source.slice(i);let m;
    if((m=rest.match(/^"(?:\\.|[^"\\])*"/))){try{out.push(["value",JSON.parse(m[0])]);}catch{throw new PrimoraError("I couldn't read that text string.");}}
    else if((m=rest.match(/^'(?:\\.|[^'\\])*'/))){out.push(["value",m[0].slice(1,-1).replace(/\\([\\'"nrt])/g,(_,c)=>({n:"\n",r:"\r",t:"\t"}[c]??c))]);}
    else if((m=rest.match(/^\d+(?:\.\d+)?/)))out.push(["value",Number(m[0])]);
    else if((m=rest.match(/^(?:is\s+at\s+least|is\s+at\s+most|is\s+greater\s+than|is\s+less\s+than|is\s+not)\b/i))){const phrase=m[0].toLowerCase().replace(/\s+/g," ");out.push(["operator",({"is at least":">=","is at most":"<=","is greater than":">","is less than":"<","is not":"!="})[phrase]]);}
    else if((m=rest.match(/^(?:>=|<=|==|!=|\/\/|[+\-*/%()<>])/)))out.push(["operator",m[0]]);
    else if((m=rest.match(/^[A-Za-z_][A-Za-z0-9_]*/))){const w=m[0],l=w.toLowerCase();if(l==="true"||l==="false")out.push(["value",l==="true"]);else if(["and","or","not","is"].includes(l))out.push(["operator",l==="is"?"==":l]);else out.push(["name",w]);}
    else throw new PrimoraError("Unexpected character at position "+(i+1)+".");
    i+=m[0].length;
    if(out.length>10000)throw new PrimoraError("Expression is too complex (10,000 token limit).");
  }
  out.push(["end",null]);return out;
}
const truth=v=>typeof v==="boolean"?v:typeof v==="number"?v!==0:typeof v==="string"?v.length>0:false;
function evaluate(source,vars){
  const ts=tokens(source),state={i:0};const peek=()=>ts[state.i],take=()=>ts[state.i++];
  function parse(min=0){
    const [kind,value]=take();let left;
    if(kind==="value")left=value;
    else if(kind==="name"){if(!Object.hasOwn(vars,value))throw new PrimoraError("I don't know '"+value+"'. Set it before using it.");left=vars[value];}
    else if(kind==="operator"&&["-","+","not"].includes(value)){const x=parse(6);if(value==="not")left=!truth(x);else{if(typeof x!=="number")throw new PrimoraError("The + and - signs need a number.");left=value==="-"?-x:x;}}
    else if(kind==="operator"&&value==="("){left=parse();if(peek()[1]!==")")throw new PrimoraError("I expected a closing parenthesis.");take();}
    else throw new PrimoraError("I expected a number, text, true/false or a variable.");
    while(peek()[0]==="operator"&&PRECEDENCE[peek()[1]]!==undefined&&PRECEDENCE[peek()[1]]>=min){
      const op=take()[1],p=PRECEDENCE[op];
            const right=parse(p+1);
      if(op==="and")left=truth(left)&&truth(right);
      else if(op==="or")left=truth(left)||truth(right);
      else if(op==="=="||op==="!="){const eq=typeof left===typeof right&&left===right;left=op==="=="?eq:!eq;}
      else if(["<",">","<=",">="].includes(op)){if(typeof left!==typeof right||!["number","string"].includes(typeof left))throw new PrimoraError("Compare two numbers or two pieces of text.");left=op==="<"?left<right:op===">"?left>right:op==="<="?left<=right:left>=right;}
      else if(op==="+"){if(typeof left!==typeof right||!["number","string"].includes(typeof left))throw new PrimoraError("Use + with two numbers or two pieces of text.");left+=right;}
      else {if(typeof left!=="number"||typeof right!=="number")throw new PrimoraError("Math operations need two numbers.");if(right===0&&(op==="/"||op==="%"||op==="//"))throw new PrimoraError("You cannot divide by zero.");left=op==="-"?left-right:op==="*"?left*right:op==="/"?left/right:op==="//"?Math.floor(left/right):left%right;if(!Number.isFinite(left))throw new PrimoraError("That calculation is outside the supported number range.");}
    }return left;
  }
  const value=parse();if(peek()[0]!=="end")throw new PrimoraError("There is extra text after this expression.");return value;
}
export function execute(source,inputs=[]){
  if(source.length>50000)throw new PrimoraError("Program too long (50,000 character limit).");
  const lines=source.split(/\r?\n/).map((s,i)=>({n:i+1,s:s.trim()})).filter(x=>x.s&&!x.s.startsWith("#"));
  if(lines.length>5000)throw new PrimoraError("Too many lines (5,000 limit).");
  let pos=0,steps=0,inputIndex=0;const vars=Object.create(null),output=[];
  function block(stops=[],depth=0){
    if(depth>64)throw new PrimoraError("Blocks are nested too deeply (64 limit).");
    const nodes=[];
    while(pos<lines.length){
      const {n,s}=lines[pos],word=s.split(/\s+/)[0].toLowerCase();if(stops.includes(word))break;pos++;
      if(s.startsWith("if ")){
        const yes=block(["else","end"],depth+1);let no=[];
        if(lines[pos]?.s.split(/\s+/)[0].toLowerCase()==="else"){pos++;no=block(["end"],depth+1);}
        if(lines[pos]?.s.split(/\s+/)[0].toLowerCase()!=="end")throw new PrimoraError("Line "+n+": this if block needs end.");
        pos++;nodes.push({kind:"if",n,condition:s.slice(3),yes,no});
      }else if(s.startsWith("repeat ")){
        const m=s.match(/^repeat\s+(.+)\s+times$/);if(!m)throw new PrimoraError("Line "+n+": write repeat number times.");
        const body=block(["end"],depth+1);if(lines[pos]?.s.split(/\s+/)[0].toLowerCase()!=="end")throw new PrimoraError("Line "+n+": this repeat block needs end.");
        pos++;nodes.push({kind:"repeat",n,count:m[1],body});
      }else if(["else","end"].includes(word))throw new PrimoraError("Line "+n+": unexpected "+word+".");
      else nodes.push({kind:"line",n,source:s});
    }return nodes;
  }
  const tree=block();
  function run(nodes){
    for(const node of nodes){
      if(++steps>10000)throw new PrimoraError("Execution stopped: 10,000 step limit.");
      if(node.kind==="if"){run(truth(evaluate(node.condition,vars))?node.yes:node.no);continue;}
      if(node.kind==="repeat"){const count=evaluate(node.count,vars);if(!Number.isInteger(count)||count<0||count>1000)throw new PrimoraError("Line "+node.n+": repeat needs a whole number from 0 to 1,000.");for(let i=0;i<count;i++)run(node.body);continue;}
      const s=node.source;
      if(s.startsWith("show ")){if(output.length>=1000)throw new PrimoraError("Output limit reached (1,000 lines).");output.push(String(evaluate(s.slice(5),vars)));}
      else if(s.startsWith("set ")){const m=s.match(/^set\s+([A-Za-z_][A-Za-z0-9_]*)\s+to\s+(.+)$/);if(!m)throw new PrimoraError("Line "+node.n+": write set name to value.");vars[m[1]]=evaluate(m[2],vars);}
      else if(s.startsWith("ask ")){const m=s.match(/^ask\s+("(?:\\.|[^"\\])*")\s+and\s+save\s+as\s+([A-Za-z_][A-Za-z0-9_]*)$/);if(!m)throw new PrimoraError('Line '+node.n+': write ask "question" and save as name.');const prompt=JSON.parse(m[1]);let answer;if(typeof inputs==="function")answer=inputs(prompt);else{if(inputIndex>=inputs.length)throw new PrimoraError("Line "+node.n+": no input was provided.");answer=inputs[inputIndex++];}if(answer===null||answer===undefined)throw new PrimoraError("Line "+node.n+": input was cancelled or not provided.");vars[m[2]]=String(answer);}
      else throw new PrimoraError("Line "+node.n+": unknown instruction. Try show, ask, set, if or repeat.");
    }
  }
  run(tree);return {output,variables:vars};
}
