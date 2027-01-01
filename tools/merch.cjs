// Draws the merch mockups (docs/img/merch-*.jpg) and the print-ready
// transparent PNGs. Usage: node tools/merch.cjs <print-output-folder>
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const root=path.join(__dirname,'..'),b64=f=>fs.readFileSync(path.join(root,f)).toString('base64');
const font=(n,f)=>`@font-face{font-family:'${n}';src:url(data:font/woff2;base64,${b64('docs/assets/fonts/'+f)})}`;
const css=font('Anton','anton.woff2')+font('Cor','cormorant-italic.woff2')+font('GV','great-vibes.woff2')+'*{margin:0}';
const T=(x,y,s,f,c,t,extra='')=>`<text x="${x}" y="${y}" font-size="${s}" font-family="${f}" fill="${c}" text-anchor="middle" ${extra}>${t}</text>`;
// each design is drawn in a 1000 x 1000 box
const D={
 night:(a,b)=>T(500,250,232,'Anton',a,'MAKE THE','textLength="860" lengthAdjust="spacingAndGlyphs"')+T(500,560,330,'Anton',a,'NIGHT','textLength="860" lengthAdjust="spacingAndGlyphs"')+T(500,900,362,'Anton',b,'MOVE','textLength="860" lengthAdjust="spacingAndGlyphs"'),
 good:a=>T(500,400,186,'Cor',a,'just sound')+T(500,570,186,'Cor',a,'good together')+T(500,710,48,'Anton',a,'DJ MATARI','letter-spacing="16"'),
 script:(a,b)=>T(500,372,166,'GV',a,'Make the Night')+T(500,800,440,'Anton',b,'MOVE','textLength="860" lengthAdjust="spacingAndGlyphs"'),
 name:a=>T(500,560,215,'Anton',a,'MATARI','textLength="800" lengthAdjust="spacingAndGlyphs"'),
 newyear:(a,b,g)=>T(500,215,190,'Anton',a,'MAKE THE','textLength="860" lengthAdjust="spacingAndGlyphs"')+T(500,490,290,'Anton',g,'NEW YEAR','textLength="860" lengthAdjust="spacingAndGlyphs"')+T(500,790,330,'Anton',b,'MOVE','textLength="860" lengthAdjust="spacingAndGlyphs"')+T(500,925,92,'Anton',g,'2027','letter-spacing="40"'),
 script27:(a,g)=>T(500,322,166,'GV',a,'Make the Night')+T(500,700,400,'Anton',a,'MOVE','textLength="860" lengthAdjust="spacingAndGlyphs"')+T(500,900,150,'Anton',g,'2027','letter-spacing="60"'),
 name27:g=>T(500,520,215,'Anton',g,'MATARI','textLength="800" lengthAdjust="spacingAndGlyphs"')+T(500,640,96,'Anton','#f3ecdf','2027','letter-spacing="30"'),
 room:(a,b)=>T(500,300,220,'Cor',a,'I saved')+T(500,500,220,'Cor',a,'a little room')+T(500,700,220,'Cor',a,'for you')+T(500,860,54,'Anton',b,'DJ MATARI','letter-spacing="16"')};
const put=(d,x,y,w,o=1)=>`<svg x="${x}" y="${y}" width="${w}" height="${w}" viewBox="0 0 1000 1000" opacity="${o}">${d}</svg>`;
const defs=`<defs>
<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#000" stop-opacity=".42"/><stop offset=".22" stop-color="#000" stop-opacity="0"/><stop offset=".45" stop-color="#fff" stop-opacity=".07"/><stop offset=".78" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".45"/></linearGradient>
<linearGradient id="dn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".08"/><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".3"/></linearGradient>
<filter id="bl" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="14"/></filter><filter id="s2" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="7"/></filter></defs>`;
const folds=(c,list)=>list.map(p=>`<path d="${p}" fill="none" stroke="${c}" stroke-width="15" stroke-linecap="round" filter="url(#s2)"/>`).join('');
const wrap=(bg,inner)=>`<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1200" viewBox="0 0 1200 1200">${defs}<rect width="1200" height="1200" fill="${bg}"/>${inner}</svg>`;
function tee(bg,col,rib,fold,art){
 const body='M430 190 C480 235 720 235 770 190 L905 238 Q945 255 965 300 L1075 540 L925 612 L872 505 C868 700 880 880 886 1055 Q600 1090 314 1055 C320 880 332 700 328 505 L275 612 L125 540 L235 300 Q255 255 295 238 Z';
 return wrap(bg,`<clipPath id="c"><path d="${body}"/></clipPath><path d="${body}" transform="translate(14 34)" fill="#000" opacity=".38" filter="url(#bl)"/>
 <path d="M430 190 C480 160 720 160 770 190 C730 262 470 262 430 190Z" fill="${rib}"/><path d="${body}" fill="${col}"/>
 <g clip-path="url(#c)">${folds(fold,['M328 500 C340 420 330 350 300 300','M872 500 C860 420 870 350 900 300','M340 720 C420 760 430 860 400 980','M868 690 C800 760 790 880 820 1000','M560 1080 C570 980 600 940 640 900','M190 560 C230 500 250 440 262 380','M1010 560 C970 500 950 440 938 380'])}<rect width="1200" height="1200" fill="url(#dn)"/><path d="M318 520 V1090 M882 520 V1090" stroke="#000" stroke-opacity=".3" stroke-width="40" filter="url(#bl)"/></g>
 <path d="M430 190 C480 262 720 262 770 190" fill="none" stroke="${rib}" stroke-width="24"/><path d="M416 200 C470 288 730 288 784 200" fill="none" stroke="#000" stroke-opacity=".28" stroke-width="3"/>
 <path d="M140 530 L290 602 M1060 530 L910 602 M318 1036 Q600 1070 882 1036" fill="none" stroke="#000" stroke-opacity=".28" stroke-width="3" stroke-dasharray="9 5"/>${art}`)}
function hoodie(bg,col,rib,fold,art){
 const body='M405 265 L795 265 L905 312 Q950 335 968 385 L1082 905 L960 940 L880 610 L886 1040 L314 1040 L320 610 L240 940 L118 905 L232 385 Q250 335 295 312 Z';
 return wrap(bg,`<clipPath id="c"><path d="${body}"/></clipPath><path d="${body}" transform="translate(14 34)" fill="#000" opacity=".42" filter="url(#bl)"/><path d="${body}" fill="${col}"/>
 <g clip-path="url(#c)">${folds(fold,['M320 610 C340 520 330 440 296 370','M880 610 C860 520 870 440 904 370','M200 800 C240 740 240 660 262 600','M1000 800 C960 740 960 660 938 600','M345 930 C400 900 410 860 400 800','M855 930 C800 900 790 860 800 800'])}<rect width="1200" height="1200" fill="url(#dn)"/><path d="M316 620 V1050 M884 620 V1050" stroke="#000" stroke-opacity=".4" stroke-width="40" filter="url(#bl)"/></g>
 <path d="M314 1032 H886 L880 1092 Q600 1106 320 1092Z M112 902 L244 940 L232 1000 L102 966Z M1088 902 L956 940 L968 1000 L1098 966Z" fill="${rib}"/>
 <path d="M420 850 L780 850 L838 985 L838 1032 L362 1032 L362 985Z" fill="${col}" stroke="#000" stroke-opacity=".38" stroke-width="4"/>
 <path d="M392 285 C360 180 450 92 600 92 C750 92 840 180 808 285 C780 372 680 420 600 432 C520 420 420 372 392 285Z" fill="${col}"/><path d="M392 285 C360 180 450 92 600 92 C750 92 840 180 808 285 C780 372 680 420 600 432 C520 420 420 372 392 285Z" fill="url(#sh)" opacity=".55"/>
 <path d="M452 268 C436 188 500 142 600 142 C700 142 764 188 748 268 C722 330 660 372 600 398 C540 372 478 330 452 268Z" fill="#12040a"/><path d="M452 268 C478 330 540 372 600 398 C660 372 722 330 748 268" fill="none" stroke="${rib}" stroke-width="16"/>
 <path d="M548 380 C540 430 546 470 540 512 M652 380 C660 430 654 465 662 500" fill="none" stroke="#efe7da" stroke-width="9" stroke-linecap="round"/><path d="M540 512v26M662 500v26" stroke="#caa86a" stroke-width="11"/>${art}`)}
function cap(bg,col,art){
 const crown='M285 690 C270 420 410 270 610 270 C810 270 930 420 925 690 C800 650 420 650 285 690Z';
 return wrap(bg,`<ellipse cx="610" cy="835" rx="370" ry="46" fill="#000" opacity=".45" filter="url(#bl)"/><path d="${crown}" fill="${col}"/><clipPath id="c"><path d="${crown}"/></clipPath><g clip-path="url(#c)"><rect width="1200" height="1200" fill="url(#dn)"/><path d="M270 250H940V720H270Z" fill="url(#sh)"/><path d="M610 270 C600 400 600 560 605 670 M610 270 C430 330 372 520 372 690 M610 270 C790 330 846 520 846 690" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="4"/></g>
 <ellipse cx="610" cy="270" rx="27" ry="12" fill="${col}" stroke="#000" stroke-opacity=".5" stroke-width="3"/>
 <path d="M287 690 C420 640 800 640 923 690 C975 735 985 790 955 822 C830 752 380 752 255 822 C225 790 235 735 287 690Z" fill="${col}"/><path d="M287 690 C420 640 800 640 923 690 C975 735 985 790 955 822 C830 752 380 752 255 822 C225 790 235 735 287 690Z" fill="url(#dn)"/>
 ${[0,1,2].map(i=>`<path d="M${282-i*9} ${712+i*22} C420 ${664+i*22} 800 ${664+i*22} ${928+i*9} ${712+i*22}" fill="none" stroke="#fff" stroke-opacity=".13" stroke-width="3" stroke-dasharray="9 5"/>`).join('')}${art}`)}
function tote(bg,col,art){
 const b='M290 420 L910 420 L940 1080 Q600 1100 260 1080Z';
 return wrap(bg,`<path d="${b}" transform="translate(14 28)" fill="#000" opacity=".4" filter="url(#bl)"/><path d="M420 440 C410 150 520 90 600 90 C680 90 790 150 780 440" fill="none" stroke="#b9ab93" stroke-width="34"/><path d="M420 440 C400 190 510 120 600 120 C690 120 800 190 780 440" fill="none" stroke="${col}" stroke-width="34"/>
 <path d="${b}" fill="${col}"/><clipPath id="c"><path d="${b}"/></clipPath><g clip-path="url(#c)">${folds('#00000022',['M300 520 C360 640 340 800 300 940','M905 500 C850 660 870 830 910 960','M420 1090 C440 1010 480 980 540 960'])}<rect width="1200" height="1200" fill="url(#dn)" opacity=".6"/><path d="M260 400H940V1100H260Z" fill="url(#sh)" opacity=".35"/></g>
 <path d="M288 462 H912" stroke="#000" stroke-opacity=".25" stroke-width="3" stroke-dasharray="9 5"/><path d="M403 420h34v64h-34z M763 420h34v64h-34z" fill="${col}" stroke="#000" stroke-opacity=".25" stroke-width="3"/>${art}`)}
const cover=`data:image/jpeg;base64,${b64('docs/img/make-the-night-move-cover.jpg')}`;
const poster=wrap('#3b0c16',`<rect x="222" y="172" width="796" height="896" fill="#000" opacity=".5" filter="url(#bl)"/><rect x="200" y="140" width="800" height="900" fill="#0c0a0a"/><rect x="214" y="154" width="772" height="872" fill="#f1ebe0"/><image href="${cover}" x="262" y="200" width="676" height="676"/><text x="600" y="962" font-family="Anton" font-size="46" letter-spacing="13" text-anchor="middle" fill="#14090c">KING OF THE CITY</text><path d="M214 154H986L560 1026H214Z" fill="#fff" opacity=".045"/>`);
const ivory='#f3ecdf',rose='#e0243b',gold='#d9b878',ink='#160c0e';
const M={
 'newyear-tee':tee('#1a0d2e','#121012','#1d1a1d','#00000088',put(D.newyear(ivory,rose,gold),415,345,370)),
 'newyear-hoodie':hoodie('#c9a869','#141113','#0c0a0b','#00000066',put(D.script27(ivory,gold),420,475,360)),
 'newyear-cap':cap('#3b0c16','#5b0d1a',put(D.name27(gold),400,290,420)),
 'night-tee':tee('#7d1020','#121012','#1d1a1d','#00000088',put(D.night(ivory,rose),415,350,370)),
 'together-tee':tee('#2a0b14','#efe7d9','#e2d8c6','#0000001f',put(D.good(ink),365,270,470)),
 'night-hoodie':hoodie('#d8cbb6','#5b0d1a','#4a0813','#00000055',put(D.script(ivory,ivory),420,485,360)),
 'matari-cap':cap('#c9a869','#141113',put(D.name(gold),400,290,420)),
 'room-tote':tote('#5c0f1c','#efe6d5',put(D.room(ink,rose),350,500,500)),
 'king-poster':poster};
const P={'new-year-move-2027-for-dark':D.newyear(ivory,rose,gold),'night-move-2027-script-for-dark':D.script27(ivory,gold),'matari-2027-cap':D.name27(gold),'night-move-for-dark':D.night(ivory,rose),'night-move-for-light':D.night(ink,rose),'good-together-for-light':D.good(ink),'good-together-for-dark':D.good(ivory),'night-move-script-for-dark':D.script(ivory,ivory),'matari-cap-gold':D.name(gold),'little-room-for-light':D.room(ink,rose)};
(async()=>{const b=await chromium.launch(),p=await b.newPage();
 await p.setViewportSize({width:1200,height:1200});
 for(const k in M){await p.setContent(`<style>${css}</style>${M[k]}`);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);await p.screenshot({path:`${root}/docs/img/merch-${k}.jpg`,type:'jpeg',quality:86})}
 const out=process.argv[2];
 if(out){fs.mkdirSync(out,{recursive:true});await p.setViewportSize({width:4500,height:4500});
  for(const k in P){await p.setContent(`<style>${css}</style><svg xmlns="http://www.w3.org/2000/svg" width="4500" height="4500" viewBox="0 0 1000 1000">${P[k]}</svg>`);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);await p.screenshot({path:`${out}/${k}-4500px.png`,omitBackground:true})}}
 await b.close()})();
