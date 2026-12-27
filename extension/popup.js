const $ = id => document.getElementById(id);
const urls = {gemini:"https://gemini.google.com/app",flow:"https://labs.google/fx/tools/flow"};
let job;
const statusText = s => $("status").textContent=s;

async function host(op, extra={}) {
  const r=await chrome.runtime.sendNativeMessage("local.mcp_center.studio",{op,...extra});
  if (!r || r.error) throw Error("Không tìm thấy bản nháp. Bấm Làm mới.");
  return r;
}
async function loadJob(){
  const id=$("jobs").value;
  $("reply").value="";
  $("editor").hidden=true;
  const item=await host("get",{id});
  if(id!==$("jobs").value)return;
  job=item;
  $("prompt").value=job.prompt;
  $("target").textContent=job.target==="flow"?"Google Flow":"Gemini";
  $("state").textContent=job.state+" · "+job.id.slice(0,8);
  $("editor").hidden=false;
  statusText("");
}
async function refresh(){
  const jobs=(await host("list")).jobs;
  $("jobs").replaceChildren(...jobs.map(j=>new Option(j.target+" · "+j.title,j.id)));
  $("editor").hidden=true;
  if(jobs.length)await loadJob();
  else statusText("Chưa có bản nháp. Gọi browser_prepare trong agent.");
}
function insert(target,text){
  const ok=target==="gemini"?location.origin==="https://gemini.google.com":
    target==="flow" && location.origin==="https://labs.google" && /^\/fx\/(?:[\w-]+\/)?tools\/flow(?:\/|$)/.test(location.pathname);
  if(!ok)return "Hãy mở đúng trang Gemini hoặc Flow.";
  const el=document.activeElement;
  if(!el || !(el instanceof HTMLTextAreaElement || el.isContentEditable) ||
     el.readOnly || el.disabled || (el.value||el.innerText||"").trim())
    return "Chọn ô nhập trống, hoặc dùng Sao chép để dán thủ công.";
  el.focus();
  if(el instanceof HTMLTextAreaElement){
    Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,"value").set.call(el,text);
    el.dispatchEvent(new Event("input",{bubbles:true}));
  }else{
    const range=document.createRange();
    range.selectNodeContents(el);
    range.collapse(false);
    const sel=getSelection();
    sel.removeAllRanges();
    sel.addRange(range);
    if(!document.execCommand("insertText",false,text))return "Hãy dùng Sao chép để dán thủ công.";
  }
  return "";
}
async function fill(){
  const item=job;
  const [tab]=await chrome.tabs.query({active:true,currentWindow:true});
  if(!tab.url || new URL(tab.url).origin!==new URL(urls[item.target]).origin)
    throw Error("Mở đúng trang trước khi điền.");
  const [out]=await chrome.scripting.executeScript({target:{tabId:tab.id},func:insert,args:[item.target,item.prompt]});
  if(out.result!=="")throw Error(out.result||"Không điền được.");
  await host("inserted",{id:item.id});
  statusText("Đã điền. Kiểm tra trước khi gửi.");
}
function run(fn){return ()=>fn().catch(e=>statusText(e.message));}
$("refresh").onclick=run(refresh);
$("jobs").onchange=run(loadJob);
$("open").onclick=run(()=>chrome.tabs.create({url:urls[job.target]}));
$("copy").onclick=run(async()=>{await navigator.clipboard.writeText(job.prompt);statusText("Đã sao chép.");});
$("fill").onclick=run(fill);
$("share").onclick=run(async()=>{
  if(!$("reply").value.trim())throw Error("Hãy dán phản hồi trước.");
  await host("share",{id:job.id,text:$("reply").value});
  await loadJob();statusText("Đã chia sẻ với agent.");
});
$("drop").onclick=run(async()=>{await host("delete",{id:job.id});await refresh();});
run(refresh)();
