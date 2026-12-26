// Langit, matahari, awan, hujan, ribut, kilat, pantulan jalan basah dan kemasan gambar.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { K } from './bahan.js';
import { Kelam } from './kelam.js';
const C = h => new THREE.Color(h), lerp = (a, b, t) => a + (b - a) * t, had = (v, a, b) => Math.max(a, Math.min(b, v)), licin = (a, b, v) => { const t = had((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
// tinggi matahari (darjah) -> warna atas, ufuk, cahaya matahari
const W = [[-18, 0x05070f, 0x1a1a26, 0x000000], [-7, 0x0d1730, 0x4a3a4c, 0x000000], [-1, 0x27446f, 0xc98f74, 0x4a2410], [5, 0x3a68a4, 0xf2b98a, 0xff9a50], [16, 0x2f69b4, 0xcdd3d2, 0xffcf94], [45, 0x2460b4, 0xaecbe2, 0xffeaca], [90, 0x2060b4, 0xa8c9e4, 0xfff0d8]].map(a => [a[0], C(a[1]), C(a[2]), C(a[3])]);
export class Langit {
  constructor(r, adegan, kam, tahap) {
    Object.assign(this, { r, adegan, kam, tahap }); this.jam = 17.4; this.awan = .35; this.hujan = 0; this.basah = 0; this.ribut = 0; this.sasar = { awan: .35, hujan: 0, ribut: 0 }; this.kilat = 0; this.tk = 6; this.suria = new THREE.Vector3();
    this.u = { ...K, atas: { value: C(0) }, ufuk: { value: C(0) }, awan: { value: .3 }, bulan: { value: new THREE.Vector3(-.4, .5, -.7).normalize() } };
    this.kubah = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), new THREE.ShaderMaterial({ uniforms: this.u, side: THREE.BackSide, depthWrite: false, depthTest: true, vertexShader: `varying vec3 d; void main(){ d=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*900.,1.); gl_Position=p.xyww; }`, fragmentShader: `varying vec3 d; uniform vec3 atas,ufuk,uSuria,uWarnaSuria,uKabus,bulan; uniform float awan,uMasa,uMalam,uKilat; uniform sampler2D uAwan;
      void main(){ vec3 v=normalize(d); float h=max(v.y,0.); vec3 c=mix(ufuk,atas,pow(h,.42)); float s=max(dot(v,uSuria),0.); c+=uWarnaSuria*(pow(s,900.)*22.+pow(s,60.)*.35+pow(s,7.)*.16)*(1.-awan*.75);
        // awan daripada gambar langit sebenar: r tebal, g terang, b mendung penuh
        vec2 q=vec2(atan(v.z,v.x)*.159155+uMasa*.00006,asin(clamp(v.y,0.,1.))*.63662); vec4 g=textureLod(uAwan,q,0.); float gl=awan; float m=smoothstep(.62-gl*.6,.98-gl*.25,g.r+gl*.12)*smoothstep(0.,.05,v.y); float te=smoothstep(.22,.92,g.g);
        vec3 gel=mix(atas*.42+ufuk*.36,vec3(.17,.185,.21)*(1.-uMalam*.86),gl*.8); vec3 trg=mix(ufuk*.98+uWarnaSuria*.40,vec3(.50,.53,.57)*(1.-uMalam*.88),gl*.8); vec3 w=mix(gel,trg,te); w+=uWarnaSuria*pow(s,6.)*.35*(1.-m*.5);
        float pn=smoothstep(.62,.95,gl); vec3 md=mix(vec3(.20,.215,.24),vec3(.52,.55,.59),smoothstep(.2,.85,g.b))*(1.-uMalam*.90); w=mix(w,md,pn); m=max(m,pn*smoothstep(0.,.04,v.y)); float a=g.b;
        w+=uMalam*vec3(.075,.052,.038)*(1.-h*.6); w=mix(w,uKabus,(1.-smoothstep(0.,.22,v.y))*.55); c=mix(c,w,m*.96);
        float st=step(.9972,fract(sin(dot(floor(v*230.),vec3(12.9,78.2,37.7)))*43758.5))*uMalam*(1.-m)*smoothstep(.1,.4,h)*(1.-awan); c+=st*.6; float bl=smoothstep(.9994,.9996,dot(v,bulan)); c+=vec3(1.,.96,.86)*(bl*1.6+pow(max(dot(v,bulan),0.),300.)*.18)*uMalam*(1.-m*.9);
        c=mix(uKabus,c,smoothstep(-.02,.13,v.y)); c+=uKilat*vec3(.6,.65,.8)*(.3+.7*a); gl_FragColor=vec4(c,1.); }` })); this.kubah.frustumCulled = false; this.kubah.renderOrder = -10; adegan.add(this.kubah);
    this.sun = new THREE.DirectionalLight(0xffffff, 3); this.sun.castShadow = tahap.bayang > 0; if (tahap.bayang) { this.sun.shadow.mapSize.set(tahap.bayang, tahap.bayang); const c = this.sun.shadow.camera, d = tahap.jarakBayang; c.left = c.bottom = -d; c.right = c.top = d; c.near = 10; c.far = 1100; this.sun.shadow.bias = -.0004; this.sun.shadow.normalBias = .06; this.sun.shadow.intensity = .92; } adegan.add(this.sun, this.sun.target);
    this.hemi = new THREE.HemisphereLight(0xffffff, 0x887766, 1); adegan.add(this.hemi);
    this.pm = new THREE.PMREMGenerator(r); this.envA = new THREE.Scene(); const kb = this.kubah.clone(); this.envA.add(kb); this.envT = -99;
    // hujan
    const n = tahap.hujan, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const s = new Float32Array(n * 3); for (let k = 0; k < s.length; k++) s[k] = Math.random(); g.setAttribute('s', new THREE.InstancedBufferAttribute(s, 3)); g.instanceCount = n;
    this.titis = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { ...K, angin: { value: new THREE.Vector2(1, 0) } }, transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: `attribute vec3 s; uniform float uMasa,uHujan; uniform vec2 angin; varying float a; varying vec3 w; void main(){ vec3 b=vec3(34.,20.,34.); vec3 p=s*b; p.y-=uMasa*(20.+s.x*6.); p.xz+=angin*uMasa*3.; p=mod(p-cameraPosition+b*.5,b)-b*.5+cameraPosition; vec3 dir=normalize(vec3(angin.x*.16,-1.,angin.y*.16)); vec3 v=normalize(p-cameraPosition); vec3 sd=normalize(cross(dir,v)); vec3 q=p+dir*(position.y-.5)*(.55+uHujan*.35)+sd*position.x*.0065; w=p; a=smoothstep(.6,2.4,distance(p,cameraPosition))*step(s.y,uHujan*1.1); gl_Position=projectionMatrix*viewMatrix*vec4(q,1.); }`, fragmentShader: `varying float a; varying vec3 w; uniform vec3 uKabus; uniform float uMalam; uniform sampler2D uCahaya; uniform vec4 uKawasan; void main(){ vec3 c=uKabus*1.15+.06; vec3 l=texture2D(uCahaya,(w.xz-uKawasan.xy)/uKawasan.zw).rgb; c+=l*l*uMalam*1.6; gl_FragColor=vec4(c,a*.30); }` })); this.titis.frustumCulled = false; this.titis.renderOrder = 5; adegan.add(this.titis);
    // pantulan
    this.rt = new THREE.WebGLRenderTarget(16, 16, { type: THREE.HalfFloatType, generateMipmaps: false }); K.uPantul.value = this.rt.texture; this.kc = new THREE.PerspectiveCamera(); this.satah = [new THREE.Plane(new THREE.Vector3(0, 1, 0), -.04)]; this.sorok = [];
    // kemasan
    this.komp = new EffectComposer(r, new THREE.WebGLRenderTarget(16, 16, { type: THREE.HalfFloatType, samples: tahap.msaa, ...(tahap.kelam ? { depthTexture: new THREE.DepthTexture(16, 16, THREE.UnsignedIntType) } : {}) })); this.komp.addPass(new RenderPass(adegan, kam)); if (tahap.kelam) this.komp.addPass(this.kelam = new Kelam(kam)); this.bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), .3, .7, .95); if (tahap.bloom) this.komp.addPass(this.bloom); this.komp.addPass(new OutputPass());
    this.warna = new ShaderPass({ uniforms: { tDiffuse: { value: null }, t: { value: 0 }, letih: { value: 0 }, hujan: { value: 0 }, asp: { value: 1 } }, vertexShader: `varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }`, fragmentShader: `varying vec2 u; uniform sampler2D tDiffuse; uniform float t,letih,hujan,asp; float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
      void main(){ vec2 p=u; if(hujan>.01){ vec2 g=vec2(asp*9.,9.); for(int k=0;k<2;k++){ vec2 q=u*g*(1.+float(k)*.8); q.y+=t*(.12+.1*float(k)); vec2 c=floor(q),f=fract(q)-.5; float r=h(c+float(k)*9.); float l=fract(t*.17+r); vec2 o=f-(vec2(h(c+3.),h(c+5.))-.5)*.6; float d=length(o*vec2(1.,.8)); float m=smoothstep(.13,.04,d)*step(r,hujan*.42)*sin(l*3.14); p-=o*m*.16; } }
        vec3 c=texture2D(tDiffuse,p).rgb; float l=dot(c,vec3(.299,.587,.114)); c=mix(vec3(l),c,1.10-letih*.7); c=mix(c,c*c*(3.-2.*c),.14); vec2 v=u-.5; v.x*=mix(1.,asp,.35); float d=dot(v,v); c*=1.-d*(.42+letih*1.9); c+=(h(u*917.+t)-.5)*.014; gl_FragColor=vec4(c,1.); }` }); this.komp.addPass(this.warna);
  }
  saiz(w, h, dpr) { this.komp.setPixelRatio(dpr); this.komp.setSize(w, h); this.bloom.setSize(w * dpr / 2, h * dpr / 2); const q = this.tahap.pantul; if (q) this.rt.setSize(Math.max(2, w * dpr * q | 0), Math.max(2, h * dpr * q | 0)); K.uSkrin.value.set(w * dpr, h * dpr); this.warna.uniforms.asp.value = w / h; }
  kemasKini(dt, fokus) {
    const s = this.sasar, k = 1 - Math.exp(-dt * .22), jm = this.jam; this.awan += (s.awan - this.awan) * k; this.hujan += (s.hujan - this.hujan) * k * 1.4; this.ribut += (s.ribut - this.ribut) * k; this.basah = had(this.basah + (this.hujan > .08 ? this.hujan * dt * .05 : -dt * .006), 0, 1);
    const a = (jm - 7.2) / 12.05 * Math.PI, tg = Math.sin(a), el = Math.asin(had(tg * .97, -1, 1)) * 57.3; this.suria.set(-Math.cos(a) * -1 * .95, tg, -.30).normalize(); this.suria.x = Math.cos(a) * .95; this.suria.normalize();
    let i = 0; while (i < W.length - 2 && el > W[i + 1][0]) i++; const f = had((el - W[i][0]) / (W[i + 1][0] - W[i][0]), 0, 1), mn = this.u.atas.value, uf = this.u.ufuk.value, ws = K.uWarnaSuria.value; mn.copy(W[i][1]).lerp(W[i + 1][1], f); uf.copy(W[i][2]).lerp(W[i + 1][2], f); ws.copy(W[i][3]).lerp(W[i + 1][3], f);
    const siang = licin(-6, 12, el), malam = 1 - licin(-6, 5, el), gl = this.awan, kelabu = C(0x8d969e).multiplyScalar(lerp(.035, .92, siang)); const g1 = licin(.45, 1, gl); mn.lerp(kelabu, g1 * .85); uf.lerp(kelabu.clone().multiplyScalar(1.12), g1 * .8); uf.lerp(C(0x2a2320), malam * .45);
    K.uMalam.value = had(malam + g1 * .30 * siang + this.hujan * .12, 0, 1); this.u.awan.value = gl; K.uSuria.value.copy(this.suria); K.uHujan.value = this.hujan; K.uBasah.value = this.basah; K.uKabus.value.copy(uf).lerp(mn, .16).multiplyScalar(.92); K.uKabusTebal.value = .00058 + gl * .0004 + this.hujan * .0030 + this.ribut * .002; K.uMasa.value += dt;
    // kilat
    this.kilat = Math.max(0, this.kilat - dt * 3.2); if (this.ribut > .3 && (this.tk -= dt) < 0) { this.tk = 4 + Math.random() * 9; this.kilat = 1; this.guruh?.(); } K.uKilat.value = this.kilat * (Math.random() < .35 ? .3 : 1) * .9;
    const L = this.sun, bul = el < -3, arah = bul ? this.u.bulan.value : this.suria; L.color.copy(bul ? C(0x9fb4dc) : ws); L.intensity = bul ? .16 * (1 - gl) : 4.6 * licin(-2, 10, el) * (1 - g1 * .93); const st = this.tahap.jarakBayang * 2 / (this.tahap.bayang || 1024) * 4, fx = Math.round(fokus.x / st) * st, fz = Math.round(fokus.z / st) * st; L.target.position.set(fx, 0, fz); L.position.set(fx, 0, fz).addScaledVector(arah, 560);
    { const h = this.hemi.color.copy(mn).lerp(uf, .7), l = h.r * .3 + h.g * .6 + h.b * .1; h.lerp(C(0).setRGB(l * 1.06, l, l * .94), .45); } this.hemi.groundColor.copy(uf).multiplyScalar(.50); this.hemi.intensity = lerp(.95, 1.55, siang) * (1 + g1 * .35);
    if (Math.abs(jm - this.envT) > .16 || Math.abs(gl - this.envG) > .10) { this.envT = jm; this.envG = gl; const kl = K.uKilat.value; K.uKilat.value = 0; const e = this.pm.fromScene(this.envA, .02, .1, 1000); K.uKilat.value = kl; this.env?.dispose(); this.env = e; this.adegan.environment = e.texture; } this.adegan.environmentIntensity = lerp(.85, .62, siang);
    this.titis.visible = this.hujan > .03; this.bloom.strength = lerp(.16, .62, K.uMalam.value); this.bloom.threshold = lerp(1.15, .82, K.uMalam.value); this.r.toneMappingExposure = lerp(1.28, .92, siang); this.warna.uniforms.t.value = K.uMasa.value;
  }
  lukis(dt) {
    const r = this.r, k = this.kam, rg = this.ringan || 0, n = this.bil = (this.bil || 0) + 1, lama = rg && n % 2 && K.uPantul.value; K.uPantulAda.value = 0; this.bloom.enabled = rg < 3; if (this.kelam) this.kelam.enabled = rg < 1;
    if (this.tahap.pantul && this.basah > .06 && rg < 2 && lama) K.uPantulAda.value = 1; // guna pantulan bingkai lepas
    else if (this.tahap.pantul && this.basah > .06 && rg < 2) { // kamera cermin pada y=0
      const c = this.kc; c.projectionMatrix.copy(k.projectionMatrix); k.updateMatrixWorld(); const S = new THREE.Matrix4().makeScale(1, -1, 1); c.matrixAutoUpdate = false; c.matrix.copy(S).multiply(k.matrixWorld).multiply(new THREE.Matrix4().makeScale(1, -1, 1)); c.matrixWorld.copy(c.matrix); c.matrixWorldInverse.copy(c.matrix).invert(); c.matrixWorldAutoUpdate = false;
      const P = c.projectionMatrix.clone(); P.elements[1] *= -1; P.elements[5] *= -1; P.elements[9] *= -1; c.projectionMatrix.copy(P).multiply(new THREE.Matrix4()); c.projectionMatrixInverse.copy(P).invert();
      // dua cermin (dunia dan skrin) mengekalkan arah segi tiga
      K.uPantul.value = null; const v = this.sorok.map(m => m.visible); this.sorok.forEach(m => m.visible = false); const t = this.titis.visible, sh = r.shadowMap.autoUpdate; this.titis.visible = false; r.shadowMap.autoUpdate = false; r.clippingPlanes = this.satah; const tm = r.toneMapping; r.toneMapping = THREE.NoToneMapping; r.setRenderTarget(this.rt); r.clear(); r.render(this.adegan, c); r.setRenderTarget(null); r.toneMapping = tm; r.clippingPlanes = []; r.shadowMap.autoUpdate = sh; this.titis.visible = t; this.sorok.forEach((m, i) => m.visible = v[i]); K.uPantul.value = this.rt.texture; K.uPantulAda.value = 1;
    }
    // bila peranti perlahan, bayang dilukis selang satu atau dua bingkai
    r.shadowMap.autoUpdate = !rg; if (rg) r.shadowMap.needsUpdate = n % (rg > 1 ? 3 : 2) === 0; this.komp.render(dt);
  }
}
