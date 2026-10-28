/* KaTeX 批量预渲染：stdin 收 JSON [{t:tex, d:0|1}]，stdout 回 JSON [html]
   构建期一次跑完，产物是纯静态 HTML —— 页面运行时零依赖、离线可用。 */
const path='C:/Users/ThinkPad/.workbuddy/binaries/node/workspace/node_modules/katex';
const katex=require(path);

let buf='';
process.stdin.setEncoding('utf8');
process.stdin.on('data',d=>buf+=d);
process.stdin.on('end',()=>{
  let items;
  try{ items=JSON.parse(buf); }
  catch(e){ console.error('BAD_JSON '+e.message); process.exit(2); }

  const out=items.map((it,idx)=>{
    try{
      return katex.renderToString(it.t,{
        displayMode: !!it.d,
        throwOnError: false,
        strict: false,
        trust: false,
        output: 'html'
      });   /* ⚠ 不要自己定义 \boxed 宏：KaTeX 0.19 原生支持，覆盖成 \fbox 反而报错 */
    }catch(e){
      return '<span class="texerr" title="'+String(e.message||e).replace(/"/g,'&quot;')+'">'
           + it.t.replace(/&/g,'&amp;').replace(/</g,'&lt;') + '</span>';
    }
  });
  process.stdout.write(JSON.stringify(out));
});
