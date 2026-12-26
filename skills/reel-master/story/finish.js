// The finishing pass: light, glow, surface and colour over every frame, on the graphics card.
// story.json  "style": {"finish": "film"}  or  {"finish": {"look": "film", "glow": 1.2, "relief": 0}}.  No "finish" = untouched picture.
const FINISHES={      // glow, relief (raised edges + paper fibre under a raking light), pool (drifting key light), rays, warm (warm lights / cool shadows), con (contrast), fringe (lens edge), vig
  film: {glow:.55,relief:.35,pool:.30,rays:.0,warm:.45,con:.22,fringe:.5,vig:.34},
  paper:{glow:.12,relief:.95,pool:.24,rays:.0,warm:.25,con:.12,fringe:.0,vig:.20},
  candle:{glow:.80,relief:.45,pool:.46,rays:.25,warm:.75,con:.24,fringe:.3,vig:.46},
  neon: {glow:1.25,relief:.10,pool:.12,rays:.15,warm:-.3,con:.28,fringe:.9,vig:.36},
  clean:{glow:.18,relief:.12,pool:.12,rays:.0,warm:.08,con:.08,fringe:.0,vig:.10}};
const FIN=(()=>{let g,out,src,P={},B=[],q=null;
  const VS='#version 300 es\nin vec2 p;out vec2 u;void main(){u=p*.5+.5;gl_Position=vec4(p,0,1);}',HD='#version 300 es\nprecision highp float;in vec2 u;out vec4 o;uniform sampler2D a;uniform vec2 px;';
  const FS={
    bright:HD+'void main(){vec3 c=vec3(0);for(int i=0;i<4;i++)c+=texture(a,u+px*vec2(float(i%2)*2.-1.,float(i/2)*2.-1.)).rgb*.25;c=pow(c,vec3(2.2));float l=max(c.r,max(c.g,c.b)),s=max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b));o=vec4(c*smoothstep(.42,.95,l)*(.05+.95*smoothstep(.22,.65,s)),1);}',
    copy:HD+'void main(){o=texture(a,u);}',
    blur:HD+'uniform vec2 d;void main(){vec3 c=texture(a,u).rgb*.1964;vec2 s=px*d;c+=(texture(a,u+s*1.41).rgb+texture(a,u-s*1.41).rgb)*.2969;c+=(texture(a,u+s*3.29).rgb+texture(a,u-s*3.29).rgb)*.0945;c+=(texture(a,u+s*5.18).rgb+texture(a,u-s*5.18).rgb)*.0104;o=vec4(c,1);}',
    mix:HD+`uniform sampler2D b,c,d;uniform float t;uniform float K[8];
      float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
      float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      float fib(vec2 p){return n(p*vec2(.9,.22))*.5+n(p.yx*vec2(.7,.2)+9.)*.3+n(p*.045)*.6;}
      float lum(vec2 v){return dot(texture(a,v).rgb,vec3(.3,.59,.11));}
      void main(){vec2 r=vec2(1080.,1920.),e=u-.5;
        float f=K[6]*dot(e,e)*.0045;vec3 s=vec3(texture(a,u+e*f).r,texture(a,u).g,texture(a,u-e*f).b);
        vec2 L=normalize(vec2(-.55+.25*sin(t*.5),.8)),w=vec2(2.2)/r;float dx=lum(u+vec2(w.x,0))-lum(u-vec2(w.x,0)),dy=lum(u+vec2(0,w.y))-lum(u-vec2(0,w.y));
        vec2 z=u*r;float p0=fib(z),px1=fib(z+L*1.6)-p0;
        float edge=clamp(dot(vec2(dx,dy),-L),-.5,.5);vec3 q=pow(s,vec3(2.2));
        q*=1.+K[1]*(edge*.55+px1*.42);
        vec2 k=vec2(.36+.16*sin(t*.33),.70+.05*cos(t*.41));float pool=1.-smoothstep(.05,.85,length((u-k)*vec2(.75,1.)));
        q*=1.+K[2]*(pool*1.15-.42);
        vec3 gl=texture(b,u).rgb*.75+texture(c,u).rgb*1.35*vec3(1.12,.97,.86);
        if(K[3]>0.){vec3 y=vec3(0);vec2 st=(k+vec2(-.1,.25)-u)/22.;vec2 v=u;float wt=1.;for(int i=0;i<22;i++){v+=st;y+=texture(c,v).rgb*wt;wt*=.93;}gl+=y*.16*K[3]*4.;}
        gl*=1.-.95*smoothstep(.24,.46,dot(texture(d,u).rgb,vec3(.3,.59,.11)));   // light falls into the dark; cards and paper keep crisp lettering
        q=1.-(1.-clamp(q,0.,1.))*exp(-gl*K[0]*1.15);
        q*=1.-K[7]*smoothstep(.25,.95,length(e*vec2(.95,1.25)));
        vec3 g1=pow(clamp(q,0.,1.),vec3(1./2.2));float l=dot(g1,vec3(.3,.59,.11));
        g1=mix(g1,g1*g1*(3.-2.*g1),K[5]);
        g1+=K[4]*mix(vec3(-.030,-.004,.040),vec3(.045,.012,-.040),smoothstep(.15,.8,l))*(1.-abs(l*2.-1.)*.5);
        g1+=(h(z+fract(t)*91.)-.5)/255.*1.6;o=vec4(g1,1);}`};
  const prog=f=>{const p=g.createProgram();for(const[t,s]of[[g.VERTEX_SHADER,VS],[g.FRAGMENT_SHADER,f]]){const h=g.createShader(t);g.shaderSource(h,s);g.compileShader(h);if(!g.getShaderParameter(h,g.COMPILE_STATUS))throw Error('finish: '+g.getShaderInfoLog(h));g.attachShader(p,h)}g.bindAttribLocation(p,0,'p');g.linkProgram(p);return p};
  const T=(w,h)=>{const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);for(const[k,v]of[[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D,k,v);if(!w)return t;g.texImage2D(g.TEXTURE_2D,0,g.RGBA8,w,h,0,g.RGBA,g.UNSIGNED_BYTE,null);const f=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,f);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,t,0);return{t,f,w,h}};
  const pass=(n,to,tx,sz,set)=>{const p=P[n];g.useProgram(p);g.bindFramebuffer(g.FRAMEBUFFER,to?to.f:null);g.viewport(0,0,to?to.w:out.width,to?to.h:out.height);tx.forEach((t,i)=>{g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,t);g.uniform1i(g.getUniformLocation(p,'abcd'[i]),i)});g.uniform2f(g.getUniformLocation(p,'px'),1/sz[0],1/sz[1]);set&&set(s=>g.getUniformLocation(p,s));g.drawArrays(g.TRIANGLES,0,3)};
  return{
    start(style){let f=style.finish;if(!f)return;if(typeof f=='string')f={look:f};if(f.look&&!FINISHES[f.look])throw Error('unknown finish '+f.look+': '+Object.keys(FINISHES));const s={...FINISHES[f.look||'film'],...f};
      out=document.createElement('canvas');out.width=cv.width;out.height=cv.height;g=out.getContext('webgl2',{preserveDrawingBuffer:true,antialias:false,alpha:false});if(!g){console.warn('finish: no WebGL2, picture left as drawn');return}
      q=['glow','relief','pool','rays','warm','con','fringe','vig'].map(k=>s[k]);for(const k in FS)P[k]=prog(FS[k]);
      g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
      src=T();for(const[w,h]of[[270,480],[90,160],[270,480]])B.push(T(w,h),T(w,h));cv.style.display='none';document.body.appendChild(out)},
    draw(t){if(!q)return;g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,src);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,true);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,cv);
      pass('bright',B[0],[src],[270,480]);const bl=(a,b,n)=>{for(let i=0;i<n;i++){pass('blur',b,[a.t],[a.w,a.h],l=>g.uniform2f(l('d'),1,0));pass('blur',a,[b.t],[a.w,a.h],l=>g.uniform2f(l('d'),0,1))}};
      bl(B[0],B[1],2);pass('copy',B[2],[B[0].t],[270,480]);bl(B[2],B[3],3);
      pass('copy',B[4],[src],[270,480]);bl(B[4],B[5],2);pass('mix',null,[src,B[0].t,B[2].t,B[4].t],[out.width,out.height],l=>{g.uniform1f(l('t'),t);g.uniform1fv(l('K'),q)})}}})();
