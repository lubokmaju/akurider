// Bahan dan cahaya: semua permukaan berkongsi cahaya lampu bandar, basah, kabus dan pantulan.
import * as THREE from 'three';
export const K = {                      // uniform kongsi
  uMasa: { value: 0 }, uMalam: { value: 0 }, uBasah: { value: 0 }, uHujan: { value: 0 },
  uCahaya: { value: null }, uKawasan: { value: new THREE.Vector4(-760, -1010, 1460, 2020) },
  uKabus: { value: new THREE.Color(0xbfd0dc) }, uKabusTebal: { value: 0.0011 }, uSuria: { value: new THREE.Vector3(0, 1, 0) }, uWarnaSuria: { value: new THREE.Color(1, .9, .7) },
  uPantul: { value: null }, uPantulAda: { value: 0 }, uSkrin: { value: new THREE.Vector2(1, 1) }, uBising: { value: null }, uLembap: { value: null }, uAwan: { value: null }, uKilat: { value: 0 },
};
const VERT = `
varying vec3 vW;
#ifdef DAUN
uniform float uMasa; uniform float uHujan;
#endif
`;
const VERT2 = `
vec4 wpK=vec4(transformed,1.);
#ifdef USE_INSTANCING
wpK=instanceMatrix*wpK;
#endif
wpK=modelMatrix*wpK; vW=wpK.xyz;
`;
export const FRAG = `
varying vec3 vW;
uniform float uMasa,uMalam,uBasah,uHujan,uKabusTebal,uPantulAda,uKilat; uniform sampler2D uCahaya,uPantul,uBising,uLembap; uniform vec4 uKawasan; uniform vec3 uKabus,uSuria,uWarnaSuria; uniform vec2 uSkrin;
vec4 cahayaBandar(vec3 p){ vec2 q=(p.xz-uKawasan.xy)/uKawasan.zw; vec2 e=step(vec2(0.),q)*step(q,vec2(1.)); vec4 c=texture2D(uCahaya,q); c=mix(vec4(.12,.10,.07,1.),c,e.x*e.y); c.rgb*=c.rgb; return c; }
vec3 kabuskan(vec3 c,vec3 p){ vec3 d=p-cameraPosition; float l=length(d); d/=l; float h=max(0.,(p.y+cameraPosition.y)*.5); float f=1.-exp(-l*uKabusTebal*exp(-h*.0042)); float s=pow(max(dot(d,uSuria),0.),8.); return mix(c,uKabus+uWarnaSuria*s*.22*(1.-uMalam),clamp(f,0.,1.)); }
`;
/** Tampal cahaya bandar pada mana-mana MeshStandardMaterial. o: {kepala, warna, kasar, normal, pancar, vkepala, vbadan, def} */
export function tampal(m, o = {}) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, K, o.uniform || {});
    let v = s.vertexShader, f = s.fragmentShader;
    v = v.replace('#include <common>', '#include <common>' + VERT + (o.vkepala || '')).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + (o.vbadan || '')).replace('#include <project_vertex>', VERT2 + '#include <project_vertex>');
    f = f.replace('#include <common>', '#include <common>' + FRAG + (o.kepala || ''));
    f = f.replace('#include <map_fragment>', '#include <map_fragment>\n' + (o.warna || ''));
    f = f.replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + (o.kasar || ''));
    f = f.replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n' + (o.logam || ''));
    f = f.replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + (o.normal || ''));
    f = f.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      vec4 kc=cahayaBandar(vW); float ktin=max(vW.y,0.);
      vec3 kL=kc.rgb*uMalam*8.*exp(-ktin*.13); kL=kL/(1.+max(kL.r,max(kL.g,kL.b))*.85)+uMalam*vec3(.050,.048,.056); totalEmissiveRadiance+=diffuseColor.rgb*kL*${(o.lampu ?? 1).toFixed(2)};
      totalEmissiveRadiance+=diffuseColor.rgb*uKilat*.5;
      ${o.pancar || ''}`);
    f = f.replace('#include <aomap_fragment>', `#include <aomap_fragment>
      { float ka=mix(kc.a,1.,clamp(ktin*.09,0.,1.)); reflectedLight.indirectDiffuse*=ka; reflectedLight.indirectSpecular*=mix(ka,1.,.4); }`);
    f = f.replace('#include <opaque_fragment>', (o.akhir || '') + '\n#include <opaque_fragment>\ngl_FragColor.rgb=kabuskan(gl_FragColor.rgb,vW);');
    s.vertexShader = v; s.fragmentShader = f; m.userData.shader = s;
  };
  m.customProgramCacheKey = () => (o.kunci || '') + JSON.stringify([o.warna, o.kasar, o.pancar, o.vbadan, o.lampu, o.akhir, o.normal]);
  return m;
}
export const piawai = (p, o) => tampal(new THREE.MeshStandardMaterial(p), o);
const muat = new THREE.TextureLoader();
export function tekstur(u, { ulang = true, warna = true, aniso = 8, flipY = true } = {}) {
  return new Promise((ok, no) => muat.load(u, t => { if (ulang) t.wrapS = t.wrapT = THREE.RepeatWrapping; if (warna) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; t.flipY = flipY; t.needsUpdate = true; ok(t); }, undefined, () => no(new Error('Tak dapat muat ' + u))));
}
const imej = u => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('Tak dapat muat ' + u)); i.src = u; });
/** Dua tekstur berlapis untuk muka bangunan: A = warna + topeng cermin, B = normal xy + kasar + logam */
export async function lapisMuka(n, saiz, maju) {
  const A = new Uint8Array(saiz * saiz * 4 * n), B = new Uint8Array(A.length), c = document.createElement('canvas'); c.width = c.height = saiz;
  const x = c.getContext('2d', { willReadFrequently: true }), baca = i => { x.drawImage(i, 0, 0, saiz, saiz); return x.getImageData(0, 0, saiz, saiz).data; };
  for (let k = 0; k < n; k++) {
    const [w, nn, t] = (await Promise.all(['w', 'n', 't'].map(s => imej(`textures/muka/${k}_${s}.webp`)))).map(baca); const o = k * saiz * saiz * 4;
    for (let y = 0; y < saiz; y++) for (let q = 0; q < saiz; q++) {
      const s = (y * saiz + q) * 4, d = o + ((saiz - 1 - y) * saiz + q) * 4;
      A[d] = w[s]; A[d + 1] = w[s + 1]; A[d + 2] = w[s + 2]; A[d + 3] = t[s]; B[d] = nn[s]; B[d + 1] = nn[s + 2]; B[d + 2] = t[s + 1]; B[d + 3] = t[s + 2];
    }
    maju?.(); await new Promise(r => setTimeout(r));
  }
  return [A, B].map((d, i) => { const t = new THREE.DataArrayTexture(d, saiz, saiz, n); t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; if (!i) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; t.onUpdate = () => { t.image.data = null; t.onUpdate = null; }; return t; });
}
