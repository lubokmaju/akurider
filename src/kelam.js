// Kelam sudut: bahagian yang terlindung (bawah kereta, celah dinding, kaki pokok) jadi gelap sedikit, dikira daripada kedalaman gambar.
import * as THREE from 'three';
import { Pass, FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
const V = `varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }`;
export class Kelam extends Pass {
  constructor(kam) {
    super(); this.kam = kam; this.rt = new THREE.WebGLRenderTarget(8, 8, { format: THREE.RGFormat, type: THREE.HalfFloatType, depthBuffer: false });
    const c = { tD: { value: null }, pr: { value: new THREE.Vector4() }, df: { value: new THREE.Vector2() }, px: { value: new THREE.Vector2() } };
    this.a = new THREE.ShaderMaterial({ uniforms: c, vertexShader: V, depthTest: false, depthWrite: false, fragmentShader: `precision highp float; varying vec2 u; uniform highp sampler2D tD; uniform vec4 pr; uniform vec2 df,px;
      vec3 pos(ivec2 i){ i=clamp(i,ivec2(0),textureSize(tD,0)-1); float d=texelFetch(tD,i,0).r,z=df.x*df.y/(df.y-d*(df.y-df.x)); return vec3(((vec2(i)+.5)*px*2.-1.)*pr.xy*z,-z); }
      void main(){ ivec2 c=clamp(ivec2(gl_FragCoord.xy)*2,ivec2(1),textureSize(tD,0)-2); vec2 u0=(vec2(c)+.5)*px; vec3 P=pos(c); if(-P.z>90.){ gl_FragColor=vec4(1.,-P.z,0.,1.); return; }
        ivec2 X=ivec2(1,0),Y=ivec2(0,1); vec3 r=pos(c+X)-P,l=P-pos(c-X),t=pos(c+Y)-P,b=P-pos(c-Y); vec3 N=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(t.z)<abs(b.z)?t:b));
        float g=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))))*6.2832, R=.75+min(-P.z*.03,1.2), s=0.; vec2 k=R/(-P.z)/pr.xy*.5; k=min(k,vec2(.22));
        for(int i=0;i<12;i++){ float f=(float(i)+.5)/12.,a=g+float(i)*2.39996; vec2 e=u0+vec2(cos(a),sin(a))*k*sqrt(f); if(e.x<0.||e.y<0.||e.x>1.||e.y>1.) continue; vec3 q=pos(ivec2(e/px))-P; float d2=dot(q,q); s+=max(0.,dot(q,N)-.02+P.z*.0015)/(d2+.02)*smoothstep(R*1.6,R*.5,sqrt(d2)); }
        float o=clamp(1.-s*.17*R,0.,1.); gl_FragColor=vec4(mix(o,1.,smoothstep(45.,90.,-P.z)),-P.z,0.,1.); }` });
    this.b = new THREE.ShaderMaterial({ uniforms: { tC: { value: null }, tA: { value: this.rt.texture }, tD: c.tD, df: c.df, px: c.px }, vertexShader: V, depthTest: false, depthWrite: false, fragmentShader: `precision highp float; varying vec2 u; uniform sampler2D tC,tA; uniform highp sampler2D tD; uniform vec2 df,px;
      void main(){ vec4 c=texture2D(tC,u); float d=texture2D(tD,u).r, z=df.x*df.y/(df.y-d*(df.y-df.x)), s=0., w=1e-4; for(int i=0;i<4;i++) for(int j=0;j<4;j++){ vec2 a=texture2D(tA,u+(vec2(i,j)-1.5)*px*2.).rg; float k=exp(-abs(a.y-z)/(z*.02+.05)); s+=a.x*k; w+=k; }
        float o=w>.01?s/w:1.; float tr=dot(c.rgb,vec3(.3,.6,.1)); o=mix(o,1.,smoothstep(.8,2.5,tr)); gl_FragColor=vec4(c.rgb*mix(vec3(o),vec3(o*o*.35+o*.65,o*o*.15+o*.85,o),.35),c.a); }` });
    this.q = new FullScreenQuad(this.a);
  }
  setSize(w, h) { this.rt.setSize(Math.max(2, w >> 1), Math.max(2, h >> 1)); this.a.uniforms.px.value.set(1 / w, 1 / h); }
  render(r, tulis, baca) {
    const u = this.a.uniforms, p = this.kam.projectionMatrix.elements;
    u.tD.value = baca.depthTexture; u.pr.value.set(1 / p[0], 1 / p[5], 0, 0); u.df.value.set(this.kam.near, this.kam.far);
    this.q.material = this.a; r.setRenderTarget(this.rt); this.q.render(r); this.b.uniforms.tC.value = baca.texture; this.q.material = this.b; r.setRenderTarget(this.renderToScreen ? null : tulis); this.q.render(r);
  }
}
