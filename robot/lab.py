"""Small drawings on an empty page: in which way of scaling does WebKit put a text where it should be? python3 robot/lab.py OUT"""
import sys, json, os
from playwright.sync_api import sync_playwright
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
JS = """async()=>{const res={};
const ways={
 set_scale(x,r){x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,x.canvas.width,x.canvas.height);x.scale(r,r);return [1]},
 set_direct(x,r){x.setTransform(r,0,0,r,0,0);x.clearRect(0,0,x.canvas.width/r,x.canvas.height/r);return [1]},
 reset_scale(x,r){x.resetTransform();x.clearRect(0,0,x.canvas.width,x.canvas.height);x.scale(r,r);return [1]},
 save_scale(x,r){x.clearRect(0,0,x.canvas.width,x.canvas.height);x.save();x.scale(r,r);return [1,()=>x.restore()]},
 none(x,r){x.clearRect(0,0,x.canvas.width,x.canvas.height);return [r]}};
for(const [name,way] of Object.entries(ways)) for(const shadow of [0,1]) for(const frames of [1,3]){
 const c=document.createElement('canvas');c.style.cssText='position:fixed;left:0;top:0;width:300px;height:300px';document.body.append(c);c.width=600;c.height=600;const x=c.getContext('2d');
 for(let i=0;i<frames;i++){const [k,end]=way(x,2);x.font=`600 ${40*k}px sans-serif`;x.textAlign='center';x.textBaseline='middle';x.shadowColor='#bcd0ff';x.shadowBlur=shadow?20:0;x.fillStyle='#fff';x.fillText('HHH',100*k,100*k);x.shadowBlur=0;x.beginPath();x.arc(100*k,200*k,5*k,0,7);x.fill();end&&end();await new Promise(requestAnimationFrame)}
 const box=(a,b)=>{const d=x.getImageData(0,0,600,600).data;let l=1e9,r=-1,t=1e9,m=-1;for(let j=a;j<b;j++)for(let i=0;i<600;i++)if(d[(j*600+i)*4+3]>200){l=Math.min(l,i);r=Math.max(r,i);t=Math.min(t,j);m=Math.max(m,j)}return r<0?null:[(l+r)/2,(t+m)/2,r-l]};
 res[`${name} shadow=${shadow} frames=${frames}`]=box(0,600);c.remove()}
return res}"""
with sync_playwright() as pw:
    for e in ("webkit", "chromium"):
        b = getattr(pw, e).launch(); c = b.new_context(**{k: v for k, v in pw.devices["iPhone X"].items() if k != "default_browser_type"}); p = c.new_page(); p.set_content("<body></body>")
        r = p.evaluate(JS); json.dump(r, open(f"{out}/lab-{e}.json", "w"), indent=1); print(e, json.dumps(r, indent=1)); b.close()
