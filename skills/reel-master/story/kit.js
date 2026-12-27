// Story kit. Everything here is a global for scenes.js. Units: 1080x1920. x = current 2D context.
const W=1080,H=1920,TAU=Math.PI*2,cv=document.getElementById('c'),K=innerWidth/W;cv.width=innerWidth;cv.height=innerHeight;let x=cv.getContext('2d'),V=[],A={},Z={};
// ---- maths and easing: sg(t,a,b)=progress 0..1 between two times
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),sg=(t,a,b)=>cl((t-a)/(b-a)),mix=(a,b,k)=>a+(b-a)*k,io=k=>k*k*(3-2*k),eo=k=>1-(1-k)**3,ei=k=>k**3,back=(k,s=1.7)=>k<=0?0:1+(s+1)*(k-1)**3+s*(k-1)**2;
const rn=s=>{const v=Math.sin(s*127.1+3.7)*43758.5453;return v-Math.floor(v)},wob=(t,s=0)=>Math.sin(t*2.1+s)*.5+Math.sin(t*3.7+s*2)*.3+Math.sin(t*7.9+s*3)*.2;
const word=(id,w)=>{const v=V.find(v=>v.id==id),n=s=>s.toLowerCase().replace(/^[^\p{L}\d]+|[^\p{L}\d]+$/gu,''),q=v?.words.find(q=>n(q[0])==w)||v?.words.find(q=>q[0].toLowerCase().includes(w));return q?q[1]:A[id]+.4};   // when a word is spoken
// ---- drawing: S=save/restore, P=path [[x,y] line | [cx,cy,x,y] curve | 6 numbers bezier], R=rounded rect, O=ellipse, L=stroked line/curve, G=glow, T=text
const S=f=>{x.save();f();x.restore()};
const trace=(pts,close=true)=>{x.beginPath();pts.forEach((p,i)=>p.length==2?(i?x.lineTo(...p):x.moveTo(...p)):p.length==4?x.quadraticCurveTo(...p):x.bezierCurveTo(...p));if(close)x.closePath()};
const P=(pts,col,line,w=6)=>{trace(pts);if(col){x.fillStyle=col;x.fill()}if(line){x.strokeStyle=line;x.lineWidth=w;x.lineJoin='round';x.stroke()}};
const R=(X,Y,w,h,col,r=0,line,lw=6)=>{x.beginPath();x.roundRect(X,Y,w,h,r);if(col){x.fillStyle=col;x.fill()}if(line){x.strokeStyle=line;x.lineWidth=lw;x.stroke()}};
const O=(X,Y,r,col,ry=r,line,lw=6)=>{x.beginPath();x.ellipse(X,Y,Math.max(0,r),Math.max(0,ry),0,0,TAU);if(col){x.fillStyle=col;x.fill()}if(line){x.strokeStyle=line;x.lineWidth=lw;x.stroke()}};
const L=(pts,col,w=6,dash)=>{trace(pts,false);x.strokeStyle=col;x.lineWidth=w;x.lineCap='round';x.lineJoin='round';x.setLineDash(dash||[]);x.stroke();x.setLineDash([]);x.lineCap='butt'};
const G=(X,Y,r,col,a=1,mode='screen')=>S(()=>{x.globalCompositeOperation=mode;x.globalAlpha=cl(a);const g=x.createRadialGradient(X,Y,0,X,Y,r);g.addColorStop(0,col);g.addColorStop(.35,col+'88');g.addColorStop(1,col+'00');x.fillStyle=g;x.fillRect(X-r,Y-r,2*r,2*r)});   // col must be #rrggbb
const V2=(cols,y0=0,y1=H)=>{const g=x.createLinearGradient(0,y0,0,y1);cols.forEach((c,i,q)=>g.addColorStop(i/(q.length-1),c));return g};
const bg=c=>{x.fillStyle=Array.isArray(c)?V2(c):c;x.fillRect(-900,-900,W+1800,H+1800)};
const FONT={LU:'# Luminari,PF',HN:'700 # "Helvetica Neue",Arial,sans-serif',HM:'500 # "Helvetica Neue",Arial,sans-serif',BO:'italic 700 # "Bodoni 72",PF',AV:'800 # "Avenir Next Condensed","Arial Narrow",sans-serif',PF:'800 # PF',PFi:'italic 600 # PF',SN:'700 # "Snell Roundhand",PF',TY:'# "American Typewriter","Courier New",monospace',FU:'800 # Futura,Arial,sans-serif',CO:'700 # "Courier New",monospace',GI:'600 # "Gill Sans",Arial,sans-serif',DI:'700 # Didot,PF',RO:'700 # Rockwell,Abril',CH:'# Chalkduster,PF',CP:'700 # Copperplate,PF',MF:'# "Marker Felt",Arial,sans-serif'};   // Mac fonts first, then fonts every computer has
const setF=(px,f)=>x.font=(FONT[f]||`# ${f}`).replace('#',px+'px');
const T=(s,X,Y,px,col,f='Abril',al='center',ls=0,max)=>{setF(px,f);x.letterSpacing=ls+'px';if(max){const w=x.measureText(s).width;if(w>max){px*=max/w;setF(px,f)}}x.textAlign=al;x.fillStyle=col;x.fillText(s,X,Y)};
const shadow=(f,b=50,y=24,c='rgba(0,0,0,.55)')=>S(()=>{x.shadowColor=c;x.shadowBlur=b*K;x.shadowOffsetY=y*K;f()});
const at=(X,Y,s,r,f)=>S(()=>{x.translate(X,Y);x.rotate(r);x.scale(s,s);f()});                                  // draw f around its own origin
const cam=(z,cx,cy,r,f)=>S(()=>{x.translate(W/2,H/2);x.rotate(r);x.scale(z,z);x.translate(-cx,-cy);f()});          // camera: zoom, look-at point, roll
const shade=(a,b=0,c='4,6,14')=>S(()=>{const g=x.createRadialGradient(W/2,H*.45,300,W/2,H*.45,1250);g.addColorStop(0,`rgba(${c},${b})`);g.addColorStop(1,`rgba(${c},${a})`);x.fillStyle=g;x.fillRect(-200,-200,W+400,H+400)});
const rays=(X,Y,n,col,t=0,w=.5)=>S(()=>{x.translate(X,Y);x.rotate(t);for(let i=0;i<n;i++){x.rotate(TAU/n);const h=2200*Math.tan(TAU/n*w/2);P([[0,0],[2200,-h],[2200,h]],col)}});
const hills=(y,amp,s,col,dx=0)=>{x.fillStyle=col;x.beginPath();x.moveTo(-400,H+900);for(let X=-400;X<=1500;X+=24)x.lineTo(X,y+amp*(Math.sin((X+dx)*.004+s)+.45*Math.sin((X+dx)*.011+s*2)));x.lineTo(1500,H+900);x.fill()};
const waves=(y,amp,len,col,dx)=>{x.fillStyle=col;x.beginPath();x.moveTo(-300,H+900);for(let X=-300;X<=W+300;X+=12)x.lineTo(X,y-amp*Math.abs(Math.sin((X+dx)*Math.PI/len)));x.lineTo(W+300,H+900);x.fill()};
const fall=(n,t,vy,f,s=0)=>{for(let i=0;i<n;i++)f(rn(i+s)*W,((rn(i+.5+s)*(H+200)+t*vy*(.7+.6*rn(i+.2+s)))%(H+200)+H+200)%(H+200)-100,i)};    // looping particles
const dots=(step,col,f)=>{x.fillStyle=col;let j=0;for(let Y=0;Y<H+step;Y+=step*.866,j++)for(let X=(j%2)*step/2;X<W+step;X+=step){const r=f(X,Y)*step*.62;if(r>.6){x.beginPath();x.arc(X,Y,r,0,TAU);x.fill()}}};   // halftone, f=0..1 size
const tex=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c};
const low=tex(270,480,()=>{}),lx=low.getContext('2d',{willReadFrequently:false});
const pixel=f=>{const o=x;x=lx;x.save();x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,270,480);f();x.restore();x=o;S(()=>{x.imageSmoothingEnabled=false;x.drawImage(low,0,0,W,H)})};   // pixel art: draw f on a 270x480 grid
const spr=(rows,pal,X,Y,s=1)=>rows.forEach((r,j)=>[...r].forEach((c,i)=>{if(pal[c]){x.fillStyle=pal[c];x.fillRect(Math.round(X+i*s),Math.round(Y+j*s),Math.ceil(s),Math.ceil(s))}}));   // sprite from text rows
const grains=[0,1,2,3].map(s=>tex(512,512,(g,w,h)=>{const d=g.createImageData(w,h);let q=s*9973+17;for(let i=0;i<d.data.length;i+=4){q=(q*1103515245+12345)&0x7fffffff;const v=(q>>12)&255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}g.putImageData(d,0,0)}));
const mottle=tex(270,480,(g,w,h)=>{for(let i=0;i<420;i++){const r=12+rn(i)*60,X=rn(i+.3)*w,Y=rn(i+.6)*h,q=g.createRadialGradient(X,Y,0,X,Y,r),c=rn(i+.9)>.5?'255,240,210':'0,0,10';q.addColorStop(0,`rgba(${c},.09)`);q.addColorStop(1,`rgba(${c},0)`);g.fillStyle=q;g.fillRect(X-r,Y-r,2*r,2*r)}});
// ---- motion graphics: everything lives in mo.* (k is always a 0..1 progress, usually sg(t,start,end))
const layers={},layer=(id,w,h,f)=>{const c=layers[id]||(layers[id]=document.createElement('canvas')),pw=Math.round(w*K),ph=Math.round(h*K);if(c.width!=pw||c.height!=ph){c.width=pw;c.height=ph}const o=x;x=c.getContext('2d');x.save();x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,pw,ph);x.setTransform(K,0,0,K,0,0);x.letterSpacing='0px';f();x.restore();x=o;return c};
const flat=pts=>{const o=[];let p;for(const q of pts){if(q.length==2)o.push(q);else for(let i=1;i<=24;i++){const u=i/24,v=1-u;o.push(q.length==4?[v*v*p[0]+2*u*v*q[0]+u*u*q[2],v*v*p[1]+2*u*v*q[1]+u*u*q[3]]:[v**3*p[0]+3*u*v*v*q[0]+3*u*u*v*q[2]+u**3*q[4],v**3*p[1]+3*u*v*v*q[1]+3*u*u*v*q[3]+u**3*q[5]])}p=o.at(-1)}return o};
const mo={
  draw(pts,k,col,w=8){if(k<=0)return null;const f=flat(pts),d=f.slice(1).map((p,i)=>Math.hypot(p[0]-f[i][0],p[1]-f[i][1]));let left=d.reduce((a,b)=>a+b,0)*cl(k),o=[f[0]],a=0;for(let i=0;i<d.length&&left>0;i++){const u=Math.min(1,left/(d[i]||1)),p=f[i],q=f[i+1];o.push([mix(p[0],q[0],u),mix(p[1],q[1],u)]);a=Math.atan2(q[1]-p[1],q[0]-p[0]);left-=d[i]}L(o,col,w);return[...o.at(-1),a]},   // line that draws itself; returns its tip [x,y,angle]
  arrow(pts,k,col,w=10){const q=mo.draw(pts,k,col,w);if(q)at(q[0],q[1],1,q[2],()=>L([[-w*3.4,-w*2.6],[0,0],[-w*3.4,w*2.6]],col,w))},
  num:(a,b,k)=>Math.round(mix(a,b,eo(cl(k)))).toLocaleString('en-US'),                                             // counting number as text
  odo(n,X,Y,px,col,f='HN'){setF(px,f);x.letterSpacing='0px';const dw=x.measureText('0').width,cw=x.measureText(',').width,s=String(Math.max(1,Math.ceil(n))).length,D=Math.max(1,s),tot=D*dw+Math.floor((D-1)/3)*cw;let q=X-tot/2;for(let i=D-1;i>=0;i--){const v=n/10**i,b=Math.floor(v),r=i?Math.max(0,(v-b)*10**i-10**i+1):v-b;S(()=>{x.beginPath();x.rect(q-4,Y-px*.86,dw+8,px*1.02);x.clip();for(const[j,u]of[[b,0],[b+1,1]])T(String(j%10),q+dw/2,Y+(u-r)*px,px,col,f)});q+=dw;if(i&&i%3==0){T(',',q+cw/2,Y,px,col,f);q+=cw}}},   // rolling odometer digits
  type(s,X,Y,px,col,f,k,how='rise',al='center',max){if(k<=0)return;const e=eo(k);if(max){setF(px,f);const w=x.measureText(s).width;if(w>max)px*=max/w}S(()=>{
    if(how=='rise'){x.beginPath();x.rect(-400,Y-px*1.05,W+800,px*1.4);x.clip();T(s,X,Y+(1-e)*px*1.3,px,col,f,al)}
    else if(how=='blur'){x.globalAlpha=e;if(k<1)x.filter=`blur(${(1-e)*26*K}px)`;T(s,X,Y,px*mix(1.18,1,e),col,f,al)}
    else if(how=='slam'){x.globalAlpha=cl(k*3);const z=mix(2.6,1,eo(cl(k*1.4)));x.translate(X,Y-px*.35);x.scale(z,z);T(s,0,px*.35,px,col,f,al)}
    else if(how=='keys')T(s.slice(0,Math.ceil(s.length*k)),X,Y,px,col,f,al);
    else if(how=='wave'){setF(px,f);let q=al=='center'?X-x.measureText(s).width/2:X;[...s].forEach((c,i)=>{const u=cl(k*(1+s.length*.12)-i*.12),w=x.measureText(c).width;if(u>0){S(()=>{x.globalAlpha=u;T(c,q+w/2,Y+(1-back(u))*px*.7,px,col,f)});setF(px,f)}q+=w})}
    else T(s,X,Y,px,col,f,al)})},                                                                                     // text entrance: rise, blur, slam, keys, wave
  mark(X,Y,w,h,k,col='#ffd84a'){if(k>0)S(()=>{x.globalCompositeOperation='multiply';P([[X,Y+4],[X+w*eo(k),Y-3],[X+w*eo(k)+8,Y+h-4],[X-6,Y+h+3]],col)})},   // highlighter pen
  frame(X,Y,w,h,k,col,lw=8,c=70){const e=eo(cl(k)),g=(1-e)*120;if(k>0)S(()=>{x.globalAlpha=cl(k*2);for(const a of[-1,1])for(const b of[-1,1]){const px=X+a*(w/2+g),py=Y+b*(h/2+g);L([[px-a*c,py],[px,py],[px,py-b*c]],col,lw)}})},   // focus brackets around a centre point
  ring(X,Y,r,k,col,w=26){if(k>0&&k<1)O(X,Y,r*eo(k),null,r*eo(k),col,w*(1-k)+.5)},
  burst(X,Y,r,k,cols,n=16,s=0){if(k>0&&k<1)for(let i=0;i<n;i++){const a=TAU*(i+rn(i+s)*.7)/n,d=r*(.5+.6*rn(i+s+.3))*eo(k),q=20*(1-k)*(.6+rn(i+s+.6));at(X+Math.cos(a)*d,Y+Math.sin(a)*d+260*k*k,1,a+k*6,()=>i%3?R(-q,-q*.5,q*2,q,cols[i%cols.length],3):O(0,0,q*.8,cols[i%cols.length]))}},   // confetti pop
  spokes(X,Y,r0,r1,k,col,n=12,w=9){if(k>0&&k<1)for(let i=0;i<n;i++){const a=TAU*i/n,p=mix(r0,r1,eo(k)),q=mix(r0,r1,eo(cl(k*1.6-.6)));L([[X+Math.cos(a)*q,Y+Math.sin(a)*q],[X+Math.cos(a)*p,Y+Math.sin(a)*p]],col,w)}},
  grid(step,col,dx=0,dy=0,w=2){for(let X=((dx%step)+step)%step-step*3;X<W+step*3;X+=step)L([[X,-500],[X,H+500]],col,w);for(let Y=((dy%step)+step)%step-step*3;Y<H+step*3;Y+=step)L([[-500,Y],[W+500,Y]],col,w)},
  light(t,a=.16,c='0,0,0'){S(()=>{x.filter=`blur(${34*K}px)`;x.translate(540+90*Math.sin(t*.5),900);x.rotate(-.5);for(let i=-3;i<4;i++){x.fillStyle=`rgba(${c},${a})`;x.fillRect(-1900,i*430+60*Math.sin(t*.4)-90,3800,170)}})},   // window shadows drifting over the page
  soft(px,f){S(()=>{x.filter=`blur(${px*K}px)`;f()})},                                                             // out-of-focus foreground (keep the drawing simple)
  shake(t,t0,amp=16,d=.35){const k=sg(t,t0,t0+d);return t<t0||k>=1?[0,0]:[amp*(1-k)*Math.sin(t*95),amp*(1-k)*Math.cos(t*83)]},
  bump(t,ts,amt=.07,d=.3){return ts.reduce((z,q)=>t<q||t>q+d?z:z+amt*(1-eo((t-q)/d)),1)},                            // camera punch at given times: cam(mo.bump(t,[t1,t2]),...)
  flip(X,Y,w,h,ang,front,backF,sh=.35){let c=Math.cos(ang),f=front;if(c<0){ang-=Math.PI;c=-c;f=backF||front}const im=layer('flip',w,h,()=>{x.translate(w/2,h/2);f()}),s=Math.sin(ang),n=48,pt=u=>{const z=1/(1+u*s*.34);return[X+u*w/2*c*z,z]};
    if(sh)S(()=>{x.filter=`blur(${34*K}px)`;x.fillStyle=`rgba(0,0,0,${sh})`;x.fillRect(X-w/2*c+10,Y-h/2+44,w*c,h)});
    for(let i=0;i<n;i++){const a=pt(-1+2*i/n),b=pt(-1+2*(i+1)/n),z=(a[1]+b[1])/2;if(b[0]-a[0]>.02)x.drawImage(im,i*im.width/n,0,im.width/n,im.height,a[0],Y-h/2*z,b[0]-a[0]+.8,h*z)}
    if(Math.abs(s)>.02){const a=pt(-1),b=pt(1);P([[a[0],Y-h/2*a[1]],[b[0],Y-h/2*b[1]],[b[0],Y+h/2*b[1]],[a[0],Y+h/2*a[1]]],`rgba(${s>0?'0,0,0':'255,255,255'},${.22*Math.abs(s)})`)}},   // card turning in 3D; front/back draw around 0,0 and must fill w x h
  bar(X,Y,w,h,k,col,r=14){const q=h*back(cl(k),1.1);if(q>1)R(X-w/2,Y-q,w,q,col,[r,r,0,0])},                         // grows upward from its foot
  donut(X,Y,r,k,col,w=60,bgc){if(bgc)O(X,Y,r,null,r,bgc,w);if(k>0){x.beginPath();x.arc(X,Y,r,-TAU/4,-TAU/4+TAU*cl(k));x.strokeStyle=col;x.lineWidth=w;x.lineCap='round';x.stroke();x.lineCap='butt'}},
};
// ---- quiz: a line with ask:[..], answer, level gets quizT(id): t0 timer starts, t1 answer shown. mo.timer draws the countdown
const quizT=id=>{const v=V.find(v=>v.id==id),t0=v.end-.15;return{v,t0,t1:t0+(v.think??3)}};
mo.timer=(t,t0,n,X,Y,r,col,hot,ink,f,back)=>{const u=t-t0;if(u<0||u>=n)return;const left=n-u,s=Math.ceil(left),k=u%1,c=s==1?hot:col;S(()=>{const z=eo(sg(u,0,.18))*(1+.12*(1-eo(sg(k,0,.3))));x.translate(X,Y);x.scale(z,z);O(0,0,r+16,back);mo.donut(0,0,r,left/n,c,20,'rgba(255,255,255,.14)');const a=-TAU/4+TAU*left/n;G(Math.cos(a)*r,Math.sin(a)*r,70,'#fff1b0',1);for(let i=0;i<9;i++){const q=(t*2.4+rn(i))%1,b=a+(rn(i+.4)-.5)*2.4;O(Math.cos(a)*r+Math.cos(b)*q*80,Math.sin(a)*r+Math.sin(b)*q*80+50*q*q,5*(1-q),'#ffe9a0')}T(String(s),0,r*.4,r*1.2,ink,f)});mo.ring(X,Y,r*1.9,sg(k,0,.5),c,12)};
// ---- ready-made end card: two choices and a pill. o={a:[label,colours,draw], b:[...], pill, font, when:[tA,tB,tPill]}
function versus(t,o){const[ta,tb,tp]=o.when,l=eo(sg(t,ta,ta+.3)),r=back(sg(t,tb,tb+.3),1.2),q=sg(t,tp,tp+.3),f=o.font||'AV';bg(o.a[1]);
  S(()=>{x.translate(0,(l-1)*H);x.beginPath();x.moveTo(0,-50);x.lineTo(W,-50);x.lineTo(W,mix(H,760,sg(t,tb,tb+.2)));x.lineTo(0,mix(H,900,sg(t,tb,tb+.2)));x.clip();bg(o.a[1]);T(o.a[0],540,330,112,o.ink||'#fff',f,'center',2,880);S(()=>{x.translate(540,570);o.a[2](t)})});if(o.flash!==false)mo.burst(540,830,620,sg(t,tp,tp+.9),['#fff',o.pillCol||'#ffc24a',o.ink||'#fff'],22);
  if(t>tb)S(()=>{x.translate(0,(1-r)*1100);x.beginPath();x.moveTo(0,900);x.lineTo(W,760);x.lineTo(W,H+1100);x.lineTo(0,H+1100);x.clip();bg(o.b[1]);S(()=>{x.translate(540,1110);o.b[2](t)});T(o.b[0],540,1420,112,o.inkB||o.ink||'#fff',f,'center',2,880)});
  if(q>0)at(540,830,back(q)*(1+.035*Math.sin((t-tp)*9)),-.045,()=>{setF(76,f);x.letterSpacing='0px';const w=Math.min(900,x.measureText(o.pill).width+110);R(-w/2,-66,w,132,o.pillCol||'#ffc24a',66);T(o.pill,0,27,76,o.pillInk||'#1a1210',f,'center',0,w-90)})}
// duo caption: small plain words, big italic key words, each one arriving as it is spoken
function duo(t,c,st,ws){const it=[];for(const[s,k]of ws)for(const w of k?[s]:s.split(/\s+/))if(w.trim())it.push([w.trim(),k]);const p0=st.px||74,g=18;let z=1;const sz=k=>(k?1.72:1)*p0*z,ms=()=>it.map(([w,k])=>{setF(sz(k),k?'BO':'HN');return x.measureText(w).width});x.letterSpacing='0px';let m=ms(),w=m.reduce((a,b)=>a+b,0)+g*(it.length-1);if(w>900){z=900/w;m=ms();w=900}
  let X=540-w/2;const n=Math.min(.45,(c.b-c.a)*.5)/Math.max(1,it.length);it.forEach(([s,k],i)=>{const u=c.a?sg(t,c.a+Math.max(0,i-1)*n,c.a+Math.max(0,i-1)*n+.16):1;if(u>0)S(()=>{const e=eo(u);x.globalAlpha=e;if(u<1)x.filter=`blur(${(1-e)*14*K}px)`;x.lineJoin='round';setF(sz(k),k?'BO':'HN');x.textAlign='left';const y=(c.y||st.y)+(1-e)*34;if(st.edge){x.strokeStyle=st.edge;x.lineWidth=16;x.strokeText(s,X,y)}x.fillStyle=k?st.key:st.ink;x.fillText(s,X,y)});X+=m[i]+g})}
// ---- captions: STYLE.cap = duo | pop | serif | tape | type | block
let STYLE={punch:.05,cap:'pop',ink:'#fff',key:'#ffc24a',edge:'#0a0c14',y:1470,grain:.13,mottle:.8},caps=[];
function caption(t){const c=caps.find(c=>t>=c.a&&t<c.b);if(!c)return;const st={...STYLE,...c.st},k=c.a?sg(t,c.a,c.a+.13):1,f={pop:'AV',serif:'PF',tape:'FU',type:'TY',block:'FU',duo:'HN'}[st.cap],ws=c.c.split(/(\*[^*]+\*)/).filter(Boolean).map(s=>[s.replace(/\*/g,''),s[0]=='*']);
  if(st.cap=='duo')return duo(t,c,st,ws);
  let px=st.px||{pop:112,serif:98,tape:80,type:80,block:92}[st.cap];x.letterSpacing='0px';const len=()=>{setF(px,f);return ws.reduce((q,s)=>q+x.measureText(s[0]).width,0)};let w=len();if(w>870){px*=870/w;w=len()}
  S(()=>{x.translate(540,c.y||st.y);x.textAlign='left';x.lineJoin='round';let X=-w/2;const pos=ws.map(s=>{const q=X;X+=x.measureText(s[0]).width;return q}),put=(ox=0)=>ws.forEach((s,i)=>{x.fillStyle=s[1]?st.key:st.ink;x.fillText(s[0],pos[i]+ox,0)});
    if(st.cap=='pop'){const z=mix(.82,1,back(k,2.4));x.scale(z,z);S(()=>{x.shadowColor='rgba(0,0,0,.75)';x.shadowBlur=26*K;x.shadowOffsetY=6*K;x.strokeStyle=st.edge;x.lineWidth=20;ws.forEach((s,i)=>x.strokeText(s[0],pos[i],0))});put()}
    else if(st.cap=='serif'){x.globalAlpha=k;x.strokeStyle=st.edge;x.lineWidth=12;S(()=>{x.globalAlpha*=.75;ws.forEach((s,i)=>x.strokeText(s[0],pos[i]+(1-eo(k))*40,0))});x.shadowColor=st.edge;x.shadowBlur=30*K;x.shadowOffsetY=4*K;put((1-eo(k))*40);put((1-eo(k))*40)}
    else if(st.cap=='tape'){x.rotate(c.i%2?.022:-.022);const g=eo(k);x.beginPath();x.rect(-w/2-40,-120,(w+80)*g,180);x.clip();R(-w/2-34,-px*.98,w+68,px*1.42,st.edge);put()}
    else if(st.cap=='type'){const n=c.a?Math.ceil((t-c.a)*34):99;let q=0;R(-w/2-34,-px*1.05,w+68,px*1.5,st.edge,4);ws.forEach((s,i)=>{x.fillStyle=s[1]?st.key:st.ink;x.fillText(s[0].slice(0,Math.max(0,n-q)),pos[i],0);q+=s[0].length})}
    else{x.scale(1,back(k,1.4));R(-w/2-36,-px*.98,w+72,px*1.42,st.edge,14);put()}})}
// ---- cut list and transitions: CUT = () => [[scene, 'lineId', 'transition', offsetSeconds | 'word'], ...]
let cut=[];const TR={flash:.16,whipL:.27,whipR:.27,whipU:.27,whipD:.27,zoom:.4,pull:.36,spin:.42,page:.46,tear:.42,ink:.42,tiles:.5,glitch:.26,blur:.36,drop:.3,iris:.34,slash:.28,fade:.25,shutter:.26,leak:.42,cut:0};
const clipd=(path,f)=>S(()=>{x.beginPath();path();x.clip();f()});
const pic=(c,a=1)=>{x.globalAlpha=a;x.drawImage(c,0,0,W,H);x.globalAlpha=1};
const smear=(n,f)=>{for(let j=0;j<n;j++)S(()=>f(j/(n-1||1),1/(j+1)))};   // motion blur: average n copies along the movement
const about=(z,r,f)=>S(()=>{x.translate(540,900);x.rotate(r);x.scale(z,z);x.translate(-540,-900);f()});
const slide=(vx,vy)=>(a,b,k)=>smear(9,(j,al)=>{const e=io(io(cl(k+(j-.5)*.13)));x.globalAlpha=al;x.drawImage(a,vx*e*W,vy*e*H,W,H);x.drawImage(b,-vx*(1-e)*W,-vy*(1-e)*H,W+1,H+1)});
const FX2={
  leak:(a,b,k)=>{pic(k<.42?a:b);const e=Math.sin(Math.PI*cl(k))**.8;S(()=>{x.globalCompositeOperation='screen';for(const[X,Y,r,c,g]of[[mix(-300,900,k),500,1500,'#ffb45e',1],[mix(1300,300,k),1300,1300,'#ff6a3a',.8],[mix(100,1000,k),900,900,'#fff0cc',1]])G(X,Y,r,c,e*g)});x.fillStyle=`rgba(255,232,190,${.52*e*e})`;x.fillRect(0,0,W,H)},   // warm light flares over the cut
  whipL:slide(-1,0),whipR:slide(1,0),whipU:slide(0,-1),whipD:slide(0,1),
  zoom(a,b,k){if(k<.5)smear(8,(j,al)=>about(mix(1,3.2,ei(cl(k*2)*(.86+.14*j))),0,()=>pic(a,al)));else smear(8,(j,al)=>about(mix(1.9,1,eo(cl(k*2-1)*(.8+.2*j))),0,()=>pic(b,al)))},   // dive through the picture
  pull(a,b,k,e){pic(b);about(mix(1,.02,io(k)),k*.5,()=>pic(a))},                                                    // old picture shrinks away
  spin(a,b,k){const q=k<.5;smear(9,(j,al)=>{const u=cl(k+(j-.5)*.07),r=q?ei(u*2)*1.5:-(1-eo(cl(u*2-1)))*1.5;about(1.25+.9*Math.sin(Math.PI*cl(u)),r,()=>pic(q?a:b,al))});if(k>.8)S(()=>{x.globalAlpha=sg(k,.8,1);pic(b,sg(k,.8,1))})},
  page(a,b,k,e){pic(b);const X=W*(1-io(k));S(()=>{const g=x.createLinearGradient(X,0,X+260,0);g.addColorStop(0,'rgba(0,0,0,.42)');g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.fillRect(X,0,260,H)});S(()=>{x.beginPath();x.rect(0,0,X,H);x.clip();pic(a)});const cw=Math.min(W-X,300)*Math.sin(Math.PI*cl(k*.9+.08));if(cw>2)S(()=>{const g=x.createLinearGradient(X-cw,0,X,0);g.addColorStop(0,'#cbbd9c');g.addColorStop(.45,'#fffaf0');g.addColorStop(1,'#a8997a');x.fillStyle=g;x.shadowColor='rgba(0,0,0,.5)';x.shadowBlur=50*K;x.fillRect(X-cw,-20,cw,H+40)})},   // page turns to the left
  tear(a,b,k,e,i){pic(b);const m=[];for(let j=0;j<=24;j++)m.push([540+110*(rn(j+i)-.5)+70*Math.sin(j*.7+i),j*H/24]);for(const d of[-1,1])S(()=>{const q=ei(k);x.translate(d*q*(W*.8),q*120);x.rotate(d*q*.22);x.shadowColor='rgba(0,0,0,.6)';x.shadowBlur=40*K;const ed=[...m.map(p=>[p[0]+d*-16+10*rn(p[1]),p[1]]),[d<0?-60:W+60,H],[d<0?-60:W+60,0]];P(ed,'#fffdf5');x.shadowBlur=0;trace([...m,[d<0?-60:W+60,H+5],[d<0?-60:W+60,-5]]);x.clip();pic(a)})},   // paper rips down the middle
  ink(a,b,k,e,i){pic(a);S(()=>{x.beginPath();for(let j=0;j<22;j++){const X=rn(j+i*3)*W,Y=rn(j+i*3+.4)*H,r=(300+420*rn(j+.7))*eo(cl(k*1.5-rn(j+.2)*.4));x.moveTo(X+r,Y);x.arc(X,Y,r,0,TAU)}const r=1300*ei(k);x.moveTo(540+r,900);x.arc(540,900,r,0,TAU);x.clip();pic(b)})},   // blots spread until the new picture is through
  tiles(a,b,k){pic(b);x.fillStyle=`rgba(0,0,0,${.35*(1-k)})`;x.fillRect(0,0,W,H);for(let r=0;r<8;r++)for(let c=0;c<5;c++){const u=cl(k*1.9-(r+c)*.075),q=u<.5?a:b,s=Math.abs(Math.cos(u*Math.PI)),w=W/5,h=H/8;if(u<1)x.drawImage(q,c*q.width/5,r*q.height/8,q.width/5,q.height/8,c*w+w*(1-s)/2,r*h,w*s+1,h+1)}},
  glitch(a,b,k,e,i){const q=k>.45?b:a;pic(q);const f=Math.floor(k*7);for(let j=0;j<14;j++){const y=rn(j+f*17+i)*H,h=30+150*rn(j+f*5+.3),d=(rn(j+f*9+.6)-.5)*420*(1-Math.abs(k-.45));x.drawImage(j%3?q:(q==a?b:a),0,y*K,q.width,h*K,d,y,W,h)}S(()=>{x.globalCompositeOperation='screen';x.globalAlpha=.35*(1-k);x.fillStyle=f%2?'#ff2244':'#22ddff';x.fillRect(0,rn(f)*H,W,260)})},
  blur(a,b,k){const q=Math.sin(Math.PI*k)*38*K;S(()=>{x.filter=`blur(${q}px)`;about(1.06+.08*k,0,()=>pic(a));about(1.14-.14*io(k)+.05*(1-k),0,()=>pic(b,io(k)))})},   // rack focus
  drop(a,b,k){pic(a);x.fillStyle=`rgba(0,0,0,${.5*cl(k*2)})`;x.fillRect(0,0,W,H);const q=back(k,1.1);S(()=>{x.translate(0,-H*(1-q));x.shadowColor='rgba(0,0,0,.6)';x.shadowBlur=60*K;x.drawImage(b,0,-300,W,H+300);x.shadowBlur=0;x.drawImage(b,0,0,W,H)})},   // new sheet lands on top
};
function frame(t){const i=Math.max(0,cut.findLastIndex(c=>t>=c.a)),c=cut[i],o=cut[i-1],d=TR[c.tr]||0,u=t-c.a,now=()=>S(()=>{const z=1+(i?STYLE.punch:0)*(1-eo(sg(u,0,.5)));x.translate(540,900);x.scale(z,z);x.translate(-540,-900);c.f(t,c.a,c.b,sg(t,c.a,c.b))}),old=()=>S(()=>o.f(o.b-.001,o.a,o.b,1));
  if(!o||u>=d||!d)return now();const k=u/d,e=eo(k);
  if(c.tr=='flash'){now();x.fillStyle=`rgba(255,244,215,${.9*(1-k)})`;x.fillRect(0,0,W,H)}
  else if(c.tr=='fade'){old();S(()=>{x.globalAlpha=k;now()})}
  else if(FX2[c.tr]){const a=layer('old',W,H,old),b=layer('new',W,H,now);FX2[c.tr](a,b,k,e,i)}
  else{old();clipd(()=>{if(c.tr=='iris')x.arc(540,860,1300*io(k),0,TAU);else if(c.tr=='slash'){const s=mix(-500,W+500,e);x.moveTo(-600,-10);x.lineTo(s+400,-10);x.lineTo(s-400,H+10);x.lineTo(-600,H+10)}else for(let j=0;j<8;j++)x.rect(0,j*240,W,240*e+1)},now)}}
// ---- real film: film('name',secondsSinceItStarts,{x,y,w,h centre and size, r corner, zoom, look:[0..1,0..1] what to keep in view, speed, tone:'sepia'|'bw'|'cold'}). Clips come from scripts/film.py
const FILM={},filmOver={};
const film=(n,u,o={})=>{const I=FILM[n];if(!I)throw Error(`no film clip "${n}": make it with film.py cut`);const{x:X=540,y:Y=960,w=W,h=H,r=0,zoom=1,look=[.5,.5],speed=1,tone}=o,q=Math.max(0,u)*speed*30,m=I[Math.min(I.length-1,Math.floor(q+1e-6))];if(q>I.length+1)filmOver[n]=Math.max(filmOver[n]||0,(q-I.length)/30);
  const s=Math.max(w/m.width,h/m.height)*zoom,cw=w/s,ch=h/s;S(()=>{x.beginPath();x.roundRect(X-w/2,Y-h/2,w,h,r);x.clip();if(tone)x.filter={sepia:'sepia(.75) contrast(1.1)',bw:'grayscale(1) contrast(1.15)',cold:'grayscale(.6) sepia(.25) hue-rotate(170deg) contrast(1.1)'}[tone];x.imageSmoothingQuality='high';x.drawImage(m,(m.width-cw)*look[0],(m.height-ch)*look[1],cw,ch,X-w/2,Y-h/2,w,h)})};
async function boot(){
  await Promise.all(['40px Abril','italic 600 40px PF','800 40px PF'].map(f=>document.fonts.load(f)));
  const st=await(await fetch('story.json')).json();V=await(await fetch('vo/words.json')).json();await Promise.all(Object.entries(st.film||{}).map(async([n,f])=>{FILM[n]=await Promise.all([...Array(f.frames)].map((_,i)=>new Promise((ok,no)=>{const m=new Image();m.onload=()=>ok(m);m.onerror=()=>no(Error(`film/${n} is missing pictures`));m.src=`film/${n}/${String(i+1).padStart(4,'0')}.jpg`})))}));for(const v of V){A[v.id]=v.at;Z[v.id]=v.end}
  Object.assign(STYLE,st.style||{});window.DUR=Math.round((V.at(-1).end+(st.tail??1.4))*30)/30;
  cut=CUT().map(([f,id,tr='cut',o])=>({f,tr,name:f.name,a:typeof o=='string'?word(id,o)-.08:(A[id]??0)-.1+(o||0)}));cut[0].a=0;cut.forEach((c,i)=>c.b=cut[i+1]?.a??DUR);
  const nz=s=>s.toLowerCase().replace(/[^a-z0-9]/g,'');caps=[];let n=0;
  for(const v of V){if(!v.cap)continue;const ch=v.cap.split('|'),tot=nz(ch.join('')).length;let from=0,q=0;const s=ch.map((c,i)=>{const share=v.at+(v.end-v.at)*q/tot;q+=nz(c).length;if(!i){from=1;return v===V[0]?0:v.at-.04}const first=nz(c.replace(/\*/g,'').trim().split(/\s+/)[0]),j=v.words.findIndex((w,j)=>j>=from&&nz(w[0]).startsWith(first.slice(0,4)));if(j>=0&&Math.abs(v.words[j][1]-share)<1){from=j+1;return v.words[j][1]-.04}return share});
    ch.forEach((c,i)=>caps.push({c,st:{...v.capStyle,...(v.capLook||[])[i]},i:n++,y:(v.capLook||[])[i]?.y??v.capY,a:s[i],b:i<ch.length-1?s[i+1]:Math.min(v.end+.16,(V[V.indexOf(v)+1]?.at??99)-.1)}))}
  window.INFO=()=>{if(Object.keys(FILM).length)for(const c of cut)window.render(c.b-.05);return{over:filmOver,dur:DUR,tr:cut.map(c=>[c.tr,c.a]),cut:cut.map(c=>[c.name,c.a,c.b]),caps:caps.map(c=>[c.c,c.a,c.b])}};
  window.render=t=>{t=cl(t,0,DUR-1e-4);x=cv.getContext('2d');x.setTransform(K,0,0,K,0,0);x.globalAlpha=1;x.globalCompositeOperation='source-over';x.letterSpacing='0px';x.fillStyle='#000';x.fillRect(0,0,W,H);frame(t);
    if(STYLE.mottle)S(()=>{x.globalCompositeOperation='soft-light';x.globalAlpha=STYLE.mottle;x.drawImage(mottle,0,0,W,H)});
    caption(t);
    if(STYLE.grain)S(()=>{x.setTransform(1,0,0,1,0,0);x.globalCompositeOperation='overlay';x.globalAlpha=STYLE.grain;const n=Math.floor(t*15);x.fillStyle=x.createPattern(grains[n%4],'repeat');x.translate(-(n*137%400),-(n*211%400));x.fillRect(0,0,cv.width+512,cv.height+512)})};
  if(typeof USE3D!='undefined')await import('./d3.js');
  FIN.start(STYLE);const draw=window.render;window.render=t=>{draw(t);FIN.draw(cl(t,0,DUR))};
  window.READY=true}
