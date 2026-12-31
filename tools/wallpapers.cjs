// Draws the fan-list gift (docs/img/wallpaper-*.jpg and wallpapers.jpg). Usage: node tools/wallpapers.cjs
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const root=path.join(__dirname,'..'),b64=f=>fs.readFileSync(path.join(root,f)).toString('base64');
const W=1290,H=2796,font=(n,f)=>`@font-face{font-family:'${n}';src:url(data:font/woff2;base64,${b64('docs/assets/fonts/'+f)})}`;
const css=font('Anton','anton.woff2')+font('Cor','cormorant-italic.woff2')+'*{margin:0}svg{display:block}';
const T=(y,s,f,c,t,x='')=>`<text x="645" y="${y}" font-size="${s}" font-family="${f}" fill="${c}" text-anchor="middle" ${x}>${t}</text>`;
const fit=w=>`textLength="${w}" lengthAdjust="spacingAndGlyphs"`;
const A={
 cover:`<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#02010f"/></linearGradient></defs><rect width="1290" height="2796" fill="#000"/><rect width="1290" height="960" fill="url(#g)"/><image href="data:image/jpeg;base64,${b64('docs/img/make-the-night-move-cover.jpg')}" y="950" width="1290" height="1290"/>`,
 night:`<rect width="1290" height="2796" fill="#5c0f1c"/>`+T(1330,300,'Anton','#f3ecdf','MAKE THE',fit(1010))+T(1720,400,'Anton','#f3ecdf','NIGHT',fit(1010))+T(2145,440,'Anton','#e0243b','MOVE',fit(1010))+T(2330,44,'Anton','#f3ecdf','DJ MATARI','letter-spacing="16"'),
 lyric:`<rect width="1290" height="2796" fill="#07050d"/>`+T(1390,230,'Cor','#f3ecdf','I saved')+T(1610,230,'Cor','#f3ecdf','a little room')+T(1830,230,'Cor','#f3ecdf','for you')+T(2020,44,'Anton','#d9b878','DJ MATARI','letter-spacing="16"')};
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:W,height:H}});
const shot=async(html,w,h,out)=>{await p.setViewportSize({width:w,height:h});await p.setContent(`<style>${css}</style>${html}`);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:path.join(root,'docs/img',out),type:'jpeg',quality:86})};
for(const k in A)await shot(`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">${A[k]}</svg>`,W,H,`wallpaper-${k}.jpg`);
await shot(`<div style="width:1200px;height:800px;background:#3b0c16;display:flex;gap:44px;justify-content:center;align-items:center">${Object.keys(A).map(k=>`<img src="data:image/jpeg;base64,${b64(`docs/img/wallpaper-${k}.jpg`)}" style="height:690px;border-radius:34px;border:6px solid #0c0a0a">`).join('')}</div>`,1200,800,'wallpapers.jpg');
await b.close()})();
