import json
g = json.load(open('geom.json'))
html = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:InterV;src:url(../studs/InterVariable.woff2) format('woff2');font-weight:100 900}
html,body{margin:0;background:#fff}
.stage{position:relative;width:960px;height:540px;overflow:hidden;background:#fff}
.cam{position:absolute;inset:0;transform-origin:48px 48px}
.ttl{position:absolute;left:48px;top:30px;font-family:InterV;font-weight:750;font-variation-settings:'opsz' 32;font-size:84px;line-height:.98;letter-spacing:-.04em;color:#121212}
.space{position:absolute;left:0;top:0;width:%(W)dpx;height:%(H)dpx;transform-origin:0 0}
.space img{position:absolute}
.shadow{position:absolute;height:22px;border-radius:50%%;background:radial-gradient(closest-side,rgba(18,18,18,.22),rgba(18,18,18,0));transform:translate(-50%%,-50%%)}
#sc{position:absolute;left:0;top:0;width:1px;height:1px;overflow:visible}
</style></head><body><div class="stage"><div class="cam" id="cam">
<div class="ttl">Sock<br>Conversion:</div>
<div class="shadow" id="sh1"></div><div class="shadow" id="sh2"></div>
<div class="space" id="sb"><img src="b.png" style="left:%(bx)dpx;top:%(by)dpx"></div>
<div class="space" id="sa"><img src="a_lower.png" style="left:%(ax)dpx;top:%(ay)dpx"></div>
<div class="space" id="sc2"><img src="collar.png" style="left:%(cx)dpx;top:%(cy)dpx"></div>
<svg id="sc" width="1" height="1" style="overflow:visible">
  <g id="scis">
    <g id="bladeA"><path d="M0 0 L150 -8 Q160 -4 150 2 L0 6 Z" fill="#c9ced5" stroke="#5c646d" stroke-width="2"/><path d="M0 0 L150 -8" stroke="#ffffff" stroke-width="2"/>
      <ellipse cx="-42" cy="-20" rx="30" ry="20" fill="none" stroke="#121212" stroke-width="12"/></g>
    <g id="bladeB"><path d="M0 0 L150 8 Q160 4 150 -2 L0 -6 Z" fill="#b8bec6" stroke="#5c646d" stroke-width="2"/>
      <ellipse cx="-42" cy="20" rx="30" ry="20" fill="none" stroke="#121212" stroke-width="12"/></g>
    <circle r="5" fill="#8a929b"/>
  </g>
</svg>
</div></div>
<script>
const G=%(G)s;
const clamp=v=>Math.min(1,Math.max(0,v)), mix=(a,b,t)=>a+(b-a)*t, rad=d=>d*Math.PI/180;
const expoInOut=t=>t<=0?0:t>=1?1:t<.5?Math.pow(2,20*t-10)/2:(2-Math.pow(2,-20*t+10))/2;
const expoOut=t=>t>=1?1:1-Math.pow(2,-10*t), easeIn=t=>t*t, bump=t=>t<=0||t>=1?0:Math.sin(Math.PI*t);
const backOut=(t,o=1.4)=>1+(o+1)*Math.pow(t-1,3)+o*Math.pow(t-1,2);
const S=0.32;
const soleA={x:G.sole_a[1],y:G.sole_a[2]}, soleB={x:G.sole_b[1],y:G.sole_b[2]};
const TILT=G.sole_b[0]-G.sole_a[0];           // turn that lays A's sole flat like B's
const SA=S*1.02;
const END={x:600,y:478}, START={x:660,y:362}, FLOOR=END.y+6;
const P1={x:G.P1[0],y:G.P1[1]}, P2={x:G.P2[0],y:G.P2[1]};     // the cut, front -> back, in photo A
const CC={x:(G.collar[0]+G.collar[2])/2,y:(G.collar[1]+G.collar[3])/2};                       // the collar's middle
const tf=(pos,r,s,o)=>`translate(${pos.x}px,${pos.y}px) rotate(${r}deg) scale(${s}) translate(${-o.x}px,${-o.y}px)`;
const toStage=(pos,r,s,o,pt)=>{const dx=(pt.x-o.x)*s, dy=(pt.y-o.y)*s; return {x:pos.x+dx*Math.cos(rad(r))-dy*Math.sin(rad(r)), y:pos.y+dx*Math.sin(rad(r))+dy*Math.cos(rad(r))};};
const $=id=>document.getElementById(id);
function render(p){
  // camera pulls back fast, title and boot together
  const z=expoInOut(clamp((p-.02)/.18));
  $('cam').style.transform=`scale(${mix(1.1,1,z)})`;
  // the boot: hovers; after the cut it turns flat and sets down on the ground
  const ant=clamp((p-.56)/.06), fall=clamp((p-.62)/.08), imp=clamp((p-.70)/.12);
  const land=fall;                                   // 0 hovering .. 1 on the floor
  const hovAmp=1-clamp((p-.56)/.06);
  const lift=-22*Math.sin(Math.PI/2*ant)*(1-fall);   // gathers up before the drop
  const g=easeIn(fall)*easeIn(fall)*0+fall*fall;     // gravity: accelerates all the way down
  const bounce=-bump(clamp(imp/.55))*20 - bump(clamp((imp-.55)/.3))*6;
  const hov=Math.sin(p*14)*3*hovAmp - bump(clamp((p-.46)/.07))*9;
  const pos={x:mix(START.x,END.x,g), y:mix(START.y,END.y,g)+hov+lift+bounce};
  const tiltIn=Math.sin(Math.PI/2*clamp((p-.56)/.14));
  const r=TILT*tiltIn + bump(clamp(imp/.4))*-3 + bump(clamp((imp-.4)/.3))*1.5;
  // the slam: squashes on impact
  const sq=bump(clamp(imp/.18))*.12 + bump(clamp((imp-.55)/.12))*.04;
  $('sa').style.transform=tf(pos,r,SA,soleA)+'';
  $('sa').style.transform=`translate(${pos.x}px,${pos.y}px) rotate(${r}deg) scale(${SA*(1+sq*.5)},${SA*(1-sq)}) translate(${-soleA.x}px,${-soleA.y}px)`;
  const xf=clamp((p-.695)/.025);
  $('sa').style.opacity=1-xf; $('sb').style.opacity=xf;
  $('sb').style.transform=`translate(${END.x}px,${END.y+bounce*(xf)}px) rotate(${r-TILT*tiltIn}deg) scale(${S*(1+sq*.5)},${S*(1-sq)}) translate(${-soleB.x}px,${-soleB.y}px)`;
  // shadows: a soft one under the floating boot, sharper as it lands
  const sh=$('sh1'); sh.style.left=pos.x+'px'; sh.style.top=FLOOR+'px'; const shK=Math.max(g,0)-(-bounce)/60; sh.style.width=mix(360,700,clamp(shK))+'px'; sh.style.opacity=mix(.4,1,clamp(shK));
  // the scissors: fly in, snip three times along the cut (back to front), fly off
  const inK=expoOut(clamp((p-.16)/.08)), cutK=clamp((p-.24)/.22), outK=easeIn(clamp((p-.46)/.06));
  const along={x:mix(P2.x,P1.x,cutK), y:mix(P2.y,P1.y,cutK)};
  const at=toStage(pos,r,SA,soleA,along);
  const lineAng=Math.atan2(P1.y-P2.y,P1.x-P2.x)*180/Math.PI;
  const da=rad(lineAng+r), back=105*.9; // the pivot sits behind the cut so the blades' tips meet at it
  const sx=at.x-Math.cos(da)*back+(1-inK)*380+outK*480, sy=at.y-Math.sin(da)*back-(1-inK)*140-outK*240;
  const open=cutK>0&&cutK<1 ? Math.abs(Math.sin(cutK*Math.PI*3))*14 : (cutK<=0?14:0);
  $('sc').style.transform=`translate(${sx}px,${sy}px) rotate(${lineAng+r}deg) scale(.9)`;
  $('sc').style.opacity=clamp(inK*3)*(1-clamp(outK*1.4));
  $('bladeA').setAttribute('transform',`rotate(${-open})`); $('bladeB').setAttribute('transform',`rotate(${open})`);
  // the collar: rides with the boot until cut, then slips off and drops to the ground beside it
  const relK=clamp((p-.46)/.14);
  const c0=toStage(pos,r,SA,soleA,CC);
  let cpos=c0, cr=r, cop=1;
  if(relK>0){
    const T0pos={x:START.x,y:START.y+Math.sin(.46*14)*3};
    const s0=toStage(T0pos,0,SA,soleA,CC);
    const H=42, D=760-s0.y;                         // flicks up, then falls out past the bottom
    const u=(Math.sqrt(2*H)+Math.sqrt(2*H+2*D)), g2=u*u, v0=-Math.sqrt(2*g2*H);
    cpos={x:s0.x-Math.pow(relK,1.6)*200, y:s0.y+v0*relK+0.5*g2*relK*relK};
    cr=mix(0,-520,1-Math.pow(1-relK,1.5));
    cop=1-clamp((relK-.7)/.3);
  }
  let csx=1, csy=1;
  $('sc2').style.transform=tf(cpos,cr,SA,CC)+` scale(${csx},${csy})`;
  $('sc2').style.opacity=cop; $('sh2').style.opacity=0;
}
window.render=render; render(0);
</script></body></html>""" % {
    'W': g['W'], 'H': g['H'],
    'bx': g['b'][0], 'by': g['b'][1], 'ax': g['a_lower'][0], 'ay': g['a_lower'][1], 'cx': g['collar'][0], 'cy': g['collar'][1],
    'G': json.dumps(g),
}
open('sock.html', 'w').write(html)
print('ok')
