const { chromium } = require('playwright');
const path = require('path');
const S = [
 ['01','Ugaone garniture','Oblik i dimenzije prilagođeni vašoj dnevnoj sobi','ugaone-garniture'],
 ['02','Trosjedi i dvosjedi','Udobna sjedišta čistih linija za manje i veće prostore','trosjedi-dvosjedi'],
 ['03','Kreveti','Tapacirani kreveti i uzglavlja za miran, skladan san','kreveti'],
 ['04','Fotelje','Akcentni komad za vaš miran kutak','fotelje'],
 ['05','Tapacirani namještaj','Novi komadi i osvježenje postojećeg namještaja','tapacirani-namjestaj'],
 ['06','Namještaj po mjeri','Rješenja razvijena prema vašoj ideji i prostoru','namjestaj-po-mjeri'],
];
const html=(i,t,s,n)=>`<html><body style="margin:0"><div style="width:1080px;height:1920px;position:relative;overflow:hidden;font-family:Caladea,'Bitstream Charter',serif;color:#f8f5f0;background:#302a25">
<img src="photo${+i}.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">
<div style="position:absolute;inset:0;background:linear-gradient(180deg,#302a2599 0%,#302a2500 22%,#302a2500 28%,#302a25f5 82%)"></div>
<div style="position:absolute;top:260px;left:0;right:0;text-align:center;font:600 30px Inter,sans-serif;letter-spacing:9px;text-transform:uppercase">Comfort Lukić Stil</div>
<div style="position:absolute;left:90px;right:90px;bottom:360px">
 <div style="font-size:118px;line-height:1.02;font-weight:700">${t}</div>
 <div style="width:110px;height:4px;background:#dcb995;margin:38px 0"></div>
 <div style="font:400 44px/1.4 Inter,sans-serif;max-width:800px">${s}</div>
</div></div></body></html>`;
(async()=>{
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920}});
 const fs=require('fs');
 for(const [i,t,s,n] of S){
  fs.writeFileSync(path.join(__dirname,'tmp.html'),html(i,t,s,n));
  await p.goto('file://'+path.join(__dirname,'tmp.html')); await p.waitForTimeout(400);
  await p.screenshot({path:`../out/highlight-${i}-${n}.png`});
 }
 await b.close();
})();
