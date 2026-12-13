"use strict";
const $ = id => document.getElementById(id);
const show = (id,yes=true) => $(id).hidden = !yes;
const text = (id,value) => $(id).textContent = value;
let file, original, overlay, controller, report, mode="B";
const modal=$("modal");
function dialog(title,large=false){
  text("title",title);
  $("content").replaceChildren();
  modal.classList.toggle("large",large);
  modal.showModal();
  modal.scrollTop=0;
}
$("close").onclick=()=>modal.close();
modal.onclose=()=>$("content").replaceChildren();
$("helpBtn").onclick=()=>{
  dialog("How the chart checker works");
  $("content").innerHTML=`<p><b>1. Choose a bar chart.</b> Include the entire scale and labels. Simple, solid bars work best. The examples use invented data.</p>
  <p><b>2. Check the baseline.</b> A bar’s length usually represents its value. Starting at 90 can make 100 look twice as large as 95. Standard mode (B) reads the numbers on vertical and horizontal axes.</p>
  <p><b>3. Inspect the evidence.</b> If the scale looks cut off, compare the marked bars with the original. A lie factor of 2× means the relative change looks twice as large. The range allows for rounding and ±2 pixels per endpoint.</p>
  <p><b>Missing scale?</b> Use the manual ruler or try experimental mode (C), which also compares printed values with bar lengths. It can produce more false alarms.</p>
  <p>A warning merits review. It cannot establish intent or verify the source data. The checker runs locally and does not keep a chart history.</p>`;
};
$("manual").onclick=$("openRuler").onclick=()=>{
  dialog("Manual ruler",true);
  const frame=document.createElement("iframe");
  frame.title="Measure two bars";frame.src="/ruler";
  const current=file;
  frame.onload=()=>{
    const style=document.createElement("style");
    style.textContent="header{display:none}body{background:white;color:#20211f;padding:10px}h1{font-size:26px;margin:8px 0 14px}.file,#save{background:#20211f}#guide{background:#fff0df}article,aside{border-color:#deded7}";
    frame.contentDocument.head.append(style);
    if(current)frame.contentWindow.openFile(current);
  };
  $("content").append(frame);
};
function screen(name){
  for(const id of ["start","busy","result","error"])show(id,id===name);
  window.scrollTo(0,0);
}
function reset(){
  controller?.abort();
  if(original)URL.revokeObjectURL(original);
  file=original=overlay=report=null;
  $("chart").removeAttribute("src");
  mode="B"; screen("start");
}
$("home").onclick=$("again").onclick=$("cancel").onclick=reset;
function fail(message){
  text("error",message);show("error");$("error").scrollIntoView({block:"center"});
}
const samples=[
  ["Satisfaction","Vertical bars","#ee6839","#fff0e7",[11,25,19,38]],
  ["Regional orders","Horizontal bars","#4978d1","#ebf1fe",[36,22,40,29]],
  ["Monthly sales","Vertical bars","#208776","#e3f5ef",[22,30,26,32,35]]
];
samples.forEach(([name,description,fill,bg,values],i)=>{
  const button=document.createElement("button");
  const bars=values.map((v,j)=>i===1?
    `<rect x="13" y="${10+j*10}" width="${v}" height="6" rx="1"/>`:
    `<rect x="${i?11+j*9:13+j*11}" y="${46-v}" width="${i?6:8}" height="${v}" rx="1"/>`).join("");
  button.innerHTML=`<svg viewBox="0 0 66 56" class="thumb" style="background:${bg}" aria-hidden="true"><g fill="${fill}">${bars}</g></svg><span>${name}<small>${description}</small></span><svg><use href="#arrow"/></svg>`;
  button.onclick=async()=>{
    try{
      const res=await fetch("/sample/"+i);
      if(!res.ok)throw Error();
      load(new File([await res.blob()], name+".png",{type:"image/png"}));
    }catch{fail("Could not open the example. Check that the local app is running.")}
  };
  $("cards").append(button);
});
if(navigator.platform.includes("Mac"))text("key","⌘");
$("drop").onclick=()=>$("file").click();
$("file").onchange=e=>{load(e.target.files[0]);e.target.value=""};
document.onpaste=e=>{if(!modal.open)load(e.clipboardData.files[0])};
document.ondragover=e=>{e.preventDefault();$("drop").classList.add("active")};
document.ondragleave=()=>$("drop").classList.remove("active");
document.ondrop=e=>{
  e.preventDefault();$("drop").classList.remove("active");
  if(!modal.open)load(e.dataTransfer.files[0]);
};
function load(input){
  if(!input)return;
  reset();
  if(!["image/jpeg","image/png","image/webp"].includes(input.type)||input.size>15000000)
    return fail("Choose a PNG, JPG or WebP file up to 15 MB.");
  file=input;original=URL.createObjectURL(file);
  run();
}
async function run(redraw=false){
  controller?.abort();
  const {signal}=controller=new AbortController();
  screen("busy");
  try{
    const response=await fetch("/analyze?mode="+mode+(redraw?"&confirm=yes":""),{
      method:"POST",headers:{"X-Distort":"1"},body:file,signal
    });
    if(!response.ok)throw new Error(response.status===400?
      "Choose a readable still image up to 16 megapixels.":"Couldn’t analyze this image. Try a smaller crop with the full axis visible.");
    if(redraw){
      const blob=await response.blob();
      if(signal.aborted)return;
      screen("result");
      const url=URL.createObjectURL(blob);
      preview(url,"Zero-based reconstruction");
      const link=document.createElement("button");link.className="primary";link.textContent="Save corrected PNG";
      link.onclick=()=>download(url,"corrected.png");
      $("content").append(link);
      modal.addEventListener("close",()=>URL.revokeObjectURL(url),{once:true});
    }else{
      const data=await response.json();
      if(signal.aborted)return;
      report=data.report;
      overlay=data.overlay?"data:image/png;base64,"+data.overlay:null;
      render(data.interval);
      screen("result");
    }
  }catch(err){
    if(signal.aborted)return;
    reset();fail(err instanceof TypeError?"Check that the local app is running and try again.":err.message);
  }
}
function preview(src,title){
  dialog(title,true);
  const img=new Image();img.alt=title;img.src=src;$("content").append(img);
}
$("zoom").onclick=()=>preview($("chart").src,file.name);
function view(marked){
  $("chart").src=marked?overlay:original;
  for(const id of ["original","evidence"]){
    const selected=marked===(id==="evidence");
    $(id).classList.toggle("chosen",selected);$(id).setAttribute("aria-pressed",selected);
  }
  text("legend",marked?"Gold measures bar lengths. Green marks the baseline and pink shows estimated zero where available. An edge marker indicates zero is outside the image.":report.image_size.join(" × ")+" pixels");
}
$("original").onclick=()=>view(false);
$("evidence").onclick=()=>view(true);
$("mode").onclick=()=>{mode=mode==="B"?"C":"B";run()};
$("confirm").onchange=()=>$("redraw").disabled=!$("confirm").checked;
$("redraw").onclick=()=>{if($("confirm").checked)run(true)};
function download(url,name){
  const link=document.createElement("a");
  link.href=url;link.download=name;link.click();
}
$("saveImage").onclick=()=>download(overlay,"evidence.png");
$("print").onclick=()=>window.print();
$("save").onclick=()=>{
  const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:"application/json"}));
  download(url,"distort-"+report.image_sha256.slice(0,10)+".json");
  setTimeout(()=>URL.revokeObjectURL(url),3000);
};
const explanations={
  "flag":"The vertical scale appears to start above zero. That can exaggerate differences in bar height.",
  "horizontal flag":"Zero appears to be left of the chart. Check whether the horizontal labels measure bar length.",
  "inverted flag":"Values increase downward and zero appears above the chart. Check the reversed scale.",
  "geometry flag":"The printed values and bar lengths suggest a nonzero starting point. Check each match before relying on this estimate.",
  "zero visible":"The scale includes a zero tick. Check that the bars start there. Other chart issues may still exist.",
  "review":"There wasn’t enough reliable scale information. Try a clearer crop or use the ruler to compare two bars."
};
function render(interval){
  const {status,ticks,group,blocked,lie_factor:f}=report;
  const warning=status.endsWith("flag"),zero=status==="zero visible";
  text("filename",file.name);text("mode",mode==="B"?"Try experimental mode →":"Return to standard mode →");
  text("badge",mode==="B"?"Standard · Axis check":"Experimental · Axis + printed values");
  $("badge").classList.toggle("ok",zero);
  text("verdict",warning?"Possible cut-off axis":zero?"Zero tick detected":"Manual review needed");
  text("why",explanations[status]||explanations.review);
  show("switch",!!overlay);show("saveImage",!!overlay);view(false);
  const factor=$("factor");factor.replaceChildren();
  if(f.value!==null){
    factor.innerHTML=`Lie factor · ${f.confidence} confidence<strong>${interval}</strong>
    <p>From bar ${f.pair[0]} to ${f.pair[1]}, the value changes by ${f.data_pct.toFixed(1)}% and the length by ${f.visual_pct.toFixed(1)}%.</p>
    <p>${f.reversed?"The changes go in opposite directions.":f.includes_one?"Proportional change (1×) is possible.":f.lower>1?"The bars amplify the relative change.":"The bars understate the relative change."} The range allows for rounded labels and ±2 px per endpoint.</p>`;
  }else if(warning)factor.textContent="Lie factor unavailable. "+f.reason;
  $("details").open=false;
  text("numbers","Scale readings: "+(ticks.join(", ")||"None confirmed"));
  if(group){
    const table=document.createElement("table");
    table.innerHTML="<tr><th>Bar</th><th>Value</th><th>Length</th></tr>";
    group.values.forEach((v,i)=>{
      const row=table.insertRow();
      for(const item of [i+1,v+(group.unit||""),group.lengths[i]+" px"])row.insertCell().textContent=item;
    });
    $("numbers").append(table,document.createTextNode(group.source+" · Verify against the original."));
  }
  $("confirm").checked=false;$("redraw").disabled=true;
  show("rebuild",!blocked && !!group);
  text("blocked",blocked && (warning||group)?"No redraw. "+blocked:"");
}
