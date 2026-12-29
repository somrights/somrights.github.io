/* New Year sparks: the logo and name in the red bar form out of fireworks. Stops by itself after 3 January 2027. */
(()=>{
const END=Date.UTC(2027,0,3,23,0,0);
if(Date.now()>=END||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
const br=document.querySelector('.hd .brand')||document.querySelector('header .b');if(!br)return;
const home=br.classList.contains('brand');
try{if(!home&&sessionStorage.fw)return;sessionStorage.fw=1}catch(e){}
let bar=br;while(bar&&bar!==document.body&&/^(transparent|rgba\(0, 0, 0, 0\))$/.test(getComputedStyle(bar).backgroundColor))bar=bar.parentElement;
if(!bar||bar===document.body)return;
const show=()=>{br.style.transition='opacity .5s';br.style.opacity=1};
const go=()=>{
 const B=bar.getBoundingClientRect(),W=B.width,H=B.height,D=Math.min(2,devicePixelRatio||1),I=br.querySelector('i'),N=br.querySelector('span')||br;
 if(!I||W<50||H<30||document.hidden)return;
 const ir=I.getBoundingClientRect(),nr=N.getBoundingClientRect(),cs=getComputedStyle(N),P=s=>new Path2D(s);
 const mk=()=>{const c=document.createElement('canvas');c.width=W*D;c.height=H*D;return c};
 const o=mk(),g=o.getContext('2d',{willReadFrequently:true});g.scale(D,D);
 const cx=ir.left-B.left+ir.width/2,cy=ir.top-B.top+ir.height/2,rr=ir.width/2,dc=getComputedStyle(I).backgroundColor;
 g.fillStyle=dc;g.beginPath();g.arc(cx,cy,rr,0,7);g.fill();
 const sr=br.querySelector('svg').getBoundingClientRect(),k=sr.height/92;
 g.save();g.translate(sr.left-B.left,sr.top-B.top);g.scale(k,k);g.translate(-4,-4);
 g.fillStyle='#b8001c';g.fill(P('M32 6H88L78 25H36a8.5 8.5 0 0 0 0 17H56L48 58H32A26 26 0 0 1 32 6z'));
 g.fillStyle='#17181a';g.fill(P('M68 94H12L22 75H64a8.5 8.5 0 0 0 0-17H51.5L59.5 42H68A26 26 0 0 1 68 94z'));
 g.fillStyle=dc;g.fill(P('M35 25H65V42H67V47a17 17 0 0 1-10 15.5V75H43V62.5A17 17 0 0 1 33 47V42h2z'));
 g.strokeStyle='#b8001c';g.lineCap='round';g.lineWidth=15;g.stroke(P('M50 36.5V46.5'));g.strokeStyle='#17181a';g.lineWidth=3.8;g.stroke(P('M37.5 46v1a12.5 12.5 0 0 0 25 0v-1M50 60v9M44 70h12'));g.restore();
 g.fillStyle=cs.color;g.font=`${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;if('letterSpacing'in g&&cs.letterSpacing!=='normal')g.letterSpacing=cs.letterSpacing;
 const txt=N.textContent.trim(),m=g.measureText(txt),as=m.fontBoundingBoxAscent||nr.height*.75,de=m.fontBoundingBoxDescent||nr.height*.25;
 g.fillText(txt,nr.left-B.left,nr.top-B.top+(nr.height-as-de)/2+as);
 const d=g.getImageData(0,0,o.width,o.height).data,R=Math.random,gold=['255,212,106','255,255,255','255,236,170'],sh=[],st=Math.max(2,Math.round(D*.95)),nx=nr.left-B.left,nw=nr.width;
 for(let y=0;y<o.height;y+=st)for(let X=0;X<o.width;X+=st){const i=(y*o.width+X)*4;if(d[i+3]<140)continue;const px=X/D,l=px<cx+rr+3,f=px<nx+nw*.45,a=R()*6.283,v=30+R()*240;
  sh.push({x:px,y:y/D,c:`rgb(${d[i]},${d[i+1]},${d[i+2]})`,k:gold[R()*3|0],tb:l?.7:f?1.6:2,bx:l?cx:nx+nw*(f?.24:.74),by:cy-(l?0:4),vx:Math.cos(a)*v,vy:Math.sin(a)*v*.55,d:R()*.35})}
 if(!sh.length)return;
 const cv=mk();cv.setAttribute('aria-hidden','true');cv.style.cssText='position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:3';
 if(getComputedStyle(bar).position==='static')bar.style.position='relative';bar.appendChild(cv);
 const x=cv.getContext('2d'),bg=[],rk=[[cx,cy,.7],[nx+nw*.24,cy-4,1.6],[nx+nw*.74,cy-4,2]],L=nx+nw+20,wide=Math.max(20,W-L-20);
 for(let i=0;i<Math.min(16,8+W/200);i++){const X=L+R()*wide,Y=H*(.3+R()*.35),t=1+i*.45;rk.push([X,Y,t]);for(let q=0;q<40;q++){const a=q/40*6.283,v=(q%2?95:55)+R()*12;bg.push({x:X,y:Y,t,vx:Math.cos(a)*v,vy:Math.sin(a)*v*.8,c:gold[q%3]})}}
 const ease=u=>u<=0?0:u>=1?1:u*u*(3-2*u),pos=(s,t)=>{const q=t-s.tb,e=(1-Math.exp(-3*q))/3,u=ease((q-.35-s.d)/.95),X=s.bx+s.vx*e,Y=s.by+s.vy*e+9*q*q;return[X+(s.x-X)*u,Y+(s.y-Y)*u,u]};
 br.style.opacity=0;setTimeout(show,3700);
 let t0=0;const end=9;
 const fr=n=>{t0=t0||n;const t=(n-t0)/1e3;if(t>end){cv.remove();show();return}
  x.setTransform(D,0,0,D,0,0);x.clearRect(0,0,W,H);x.lineCap='round';
  for(const[X,Y,b]of rk){const q=(t-b+.5)/.5;if(q>0&&q<1){x.fillStyle='rgba(255,225,150,.95)';for(let z=0;z<8;z++){const w=Math.max(0,q-z*.04);x.beginPath();x.arc(X,H+(Y-H)*(1-(1-w)**2),1.6-z*.15,0,7);x.fill()}}}
  for(const s of bg){const q=t-s.t;if(q<0||q>1.1)continue;const f=z=>{const e=(1-Math.exp(-3*z))/3;return[s.x+s.vx*e,s.y+s.vy*e+9*z*z]},a=f(q),b=f(Math.max(0,q-.08));x.strokeStyle=`rgba(${s.c},${.95*(1-q/1.1)})`;x.lineWidth=1.3;x.beginPath();x.moveTo(b[0],b[1]);x.lineTo(a[0],a[1]);x.stroke()}
  if(t<4.2){x.globalAlpha=Math.min(1,(4.2-t)/.4);for(const s of sh){if(t<s.tb)continue;const a=pos(s,t);if(a[2]<.85){const b=pos(s,Math.max(s.tb,t-.03));x.strokeStyle=`rgb(${s.k})`;x.lineWidth=1;x.beginPath();x.moveTo(b[0],b[1]);x.lineTo(a[0]+.01,a[1]);x.stroke()}else{x.fillStyle=s.c;x.fillRect(a[0],a[1],st/D+.02,st/D+.02)}}x.globalAlpha=1}
  requestAnimationFrame(fr)};
 requestAnimationFrame(fr)};
const start=()=>{try{go()}catch(e){br.style.opacity=1}};
const F=document.fonts&&document.fonts.ready?document.fonts.ready:Promise.resolve();
Promise.race([F,new Promise(r=>setTimeout(r,2500))]).then(()=>setTimeout(start,250));
})();
