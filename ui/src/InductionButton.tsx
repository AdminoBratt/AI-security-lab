// From 21st.dev "Induction Button" (Admino's pick, id 25592): electric arcs crawl around the button's edge,
// thicken on hover and flash on click. Its button shader is kept as published; the page around it (iframe,
// CDN scripts, fonts, background canvas) is dropped, and the arc colour comes from `tint` so Stop can glow red.
import {useEffect, useRef, type ButtonHTMLAttributes} from 'react';

const VS = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
const FS = `precision highp float;
uniform vec2 u_res; uniform float u_time; uniform float u_arcs; uniform float u_flash; uniform vec3 u_tint;
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453123);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);vec2 u=f*f*(3.0-2.0*f);
  return mix(mix(hash(i),hash(i+vec2(1.,0.)),u.x),mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.,1.)),u.x),u.y);}
float fbm(vec2 p){float v=0.0;float a=0.5;for(int i=0;i<4;i++){v+=a*noise(p);p=p*2.05+vec2(9.7,3.1);a*=0.5;}return v;}
float sdRBox(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.0))+min(max(q.x,q.y),0.0)-r;}
void main(){
  vec2 p=(gl_FragCoord.xy-0.5*u_res)/u_res.y; float ar=u_res.x/u_res.y;
  vec2 hs=vec2(ar*0.5-0.2,0.5-0.2); float d=sdRBox(p,hs,0.14); float t=u_time;
  float hover=clamp(u_arcs/6.0,0.0,1.0); vec3 col=vec3(0.0);
  float plate=1.0-smoothstep(-0.004,0.004,d);
  vec3 plateCol=vec3(0.04,0.05,0.055)+vec3(0.014,0.022,0.035)*fbm(p*9.0)+u_tint*0.33*exp(d*9.0)*(0.25+hover*0.6);
  col=mix(col,plateCol,plate);
  float a=atan(p.y,p.x); vec3 arcCol=vec3(0.0);
  for(int i=0;i<6;i++){float fi=float(i);float w=clamp(u_arcs-fi,0.0,1.0);
    float n1=fbm(vec2(a*2.4+fi*11.3,t*(1.6+fi*0.27)+fi*53.1));float off=(n1-0.5)*(0.11+u_flash*0.1);
    float seg=0.3+0.7*smoothstep(0.35,0.75,noise(vec2(a*1.8+fi*7.7,t*(0.9+fi*0.13)+fi*19.0)));
    float g=0.0042/(abs(d+off)+0.006);
    arcCol+=(u_tint*g+mix(u_tint,vec3(1.0),0.6)*g*g*0.55)*w*seg;}
  float outerMask=1.0-smoothstep(0.04,0.15,d);
  col+=arcCol*(0.6+0.4*hover)*outerMask;
  col+=mix(u_tint,vec3(1.0),0.8)*(0.006/(abs(d)+0.006))*u_flash*1.5*outerMask;
  col+=mix(u_tint,vec3(1.0),0.7)*u_flash*0.16*outerMask;
  gl_FragColor=vec4(col,max(max(col.r,col.g),col.b)+plate);
}`;

// Arc colours as RGB 0..1, kept as constants so the shader isn't rebuilt on every render.
export const GO: [number, number, number] = [0.0, 0.75, 0.9]; // the published cyan
export const HALT: [number, number, number] = [0.95, 0.2, 0.25];

type Props = ButtonHTMLAttributes<HTMLButtonElement> & {label: string; tint: [number, number, number]; still?: boolean};

export function InductionButton({label, tint, still, disabled, className, ...rest}: Props) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const state = useRef({arcs: 2.4, target: 2.4, flash: 0});
  useEffect(() => {
    const c = canvas.current!;
    const gl = c.getContext('webgl', {premultipliedAlpha: false});
    if (!gl) return; // the button still works, just without arcs
    const shader = (type: number, src: string) => {
      const s = gl.createShader(type)!;
      gl.shaderSource(s, src);
      gl.compileShader(s);
      return s;
    };
    const prog = gl.createProgram()!;
    gl.attachShader(prog, shader(gl.VERTEX_SHADER, VS));
    gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, FS));
    gl.linkProgram(prog);
    gl.useProgram(prog);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const at = gl.getAttribLocation(prog, 'p');
    gl.enableVertexAttribArray(at);
    gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
    const u = (n: string) => gl.getUniformLocation(prog, n);
    gl.uniform3f(u('u_tint'), ...tint);
    let crawl = 0, last = performance.now(), raf = 0;
    const frame = (now: number) => {
      const s = state.current, dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      s.arcs += (s.target - s.arcs) * Math.min(1, dt * 5);
      s.flash *= Math.exp(-3.6 * dt);
      crawl += dt * (0.6 + (s.arcs / 6) * 1.1 + s.flash * 2);
      const w = Math.round(c.clientWidth * devicePixelRatio), h = Math.round(c.clientHeight * devicePixelRatio);
      if (c.width !== w || c.height !== h) { c.width = w; c.height = h; gl.viewport(0, 0, w, h); }
      gl.uniform2f(u('u_res'), w, h);
      gl.uniform1f(u('u_time'), still ? 3 : crawl);
      gl.uniform1f(u('u_arcs'), s.arcs);
      gl.uniform1f(u('u_flash'), s.flash);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      if (!still) raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
    return () => cancelAnimationFrame(raf);
  }, [still, tint]);
  const set = (target: number) => () => { state.current.target = disabled ? 0.6 : target; };
  useEffect(set(2.4), [disabled]);
  return (
    <button type="button" className={`induction ${className ?? ''}`} disabled={disabled} {...rest}
      onMouseEnter={set(5.8)} onMouseLeave={set(2.4)} onFocus={set(5.8)} onBlur={set(2.4)}
      onPointerDown={() => { if (!disabled) state.current.flash = 1; }}>
      <canvas ref={canvas} aria-hidden="true" />
      <span>{label}</span>
    </button>
  );
}
