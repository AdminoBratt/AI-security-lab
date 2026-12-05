// From 21st.dev "Particle Galaxy" by harshjadhavconnect (Admino's pick), trimmed to what the arena uses:
// a slowly turning spiral that tilts toward the pointer and turns when dragged.
import {useEffect, useRef} from 'react';
import * as THREE from 'three';

type Props = {colors: [string, string, string]; count?: number; still?: boolean};

export function ParticleGalaxy({colors, count = 20000, still = false}: Props) {
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = ref.current!;
    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({canvas, alpha: true, antialias: true});
    } catch {
      return; // no WebGL: the arena's own dark backdrop shows instead
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, 1, 0.1, 100);
    camera.position.z = 3;

    const spread = 2.8;
    const arms = 4;
    const pos = new Float32Array(count * 3);
    const col = new Float32Array(count * 3);
    const scale = new Float32Array(count);
    const palette = colors.map((c) => new THREE.Color(c));
    const white = new THREE.Color('#ffffff');
    const jitter = () => Math.pow(Math.random(), 3) * (Math.random() < 0.5 ? 1 : -1) * 0.3 * (spread / 2.5);
    for (let i = 0; i < count; i++) {
      const r = Math.pow(Math.random(), 0.5) * spread;
      const a = ((i % arms) / arms) * Math.PI * 2 + r * arms;
      pos.set([Math.cos(a) * r + jitter(), jitter(), Math.sin(a) * r + jitter()], i * 3);
      const c = palette[i % 3].clone().lerp(white, Math.max(0, 0.7 - r / spread));
      col.set([c.r, c.g, c.b], i * 3);
      scale[i] = Math.random();
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geometry.setAttribute('color', new THREE.BufferAttribute(col, 3));
    geometry.setAttribute('scale', new THREE.BufferAttribute(scale, 1));
    const material = new THREE.ShaderMaterial({
      uniforms: {uTime: {value: 0}},
      vertexShader: `
        uniform float uTime;
        attribute float scale;
        varying vec3 vColor;
        void main() {
          vColor = color;
          vec4 m = modelMatrix * vec4(position, 1.0);
          m.y += (sin(uTime + position.x * 10.0) * 0.5 + 0.5) * 0.02;
          vec4 v = viewMatrix * m;
          gl_Position = projectionMatrix * v;
          gl_PointSize = 9.0 * scale * (1.0 / -v.z);
        }`,
      fragmentShader: `
        varying vec3 vColor;
        void main() {
          float d = distance(gl_PointCoord, vec2(0.5));
          gl_FragColor = vec4(vColor, max(0.0, 0.6 / d - 1.2) * 0.7);
        }`,
      transparent: true,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      vertexColors: true,
    });
    const points = new THREE.Points(geometry, material);
    scene.add(points);

    const target = {x: 0.7, y: 0};
    const tilt = {x: 0, y: 0};
    const mouse = {x: 0, y: 0};
    let drag: {x: number; y: number} | null = null;
    const onMove = (e: PointerEvent) => {
      mouse.x = (e.clientX / innerWidth) * 2 - 1;
      mouse.y = -((e.clientY / innerHeight) * 2 - 1);
      if (!drag) return;
      target.y += (e.clientX - drag.x) * 0.005;
      target.x = Math.max(-1.5, Math.min(1.5, target.x + (e.clientY - drag.y) * 0.005));
      drag = {x: e.clientX, y: e.clientY};
    };
    const onDown = (e: PointerEvent) => (drag = {x: e.clientX, y: e.clientY});
    const onUp = () => (drag = null);
    canvas.addEventListener('pointerdown', onDown);
    addEventListener('pointermove', onMove);
    addEventListener('pointerup', onUp);

    const resize = () => {
      renderer.setSize(canvas.clientWidth, canvas.clientHeight, false);
      camera.aspect = canvas.clientWidth / canvas.clientHeight;
      camera.updateProjectionMatrix();
    };
    const observer = new ResizeObserver(resize);
    observer.observe(canvas);
    resize();

    const start = performance.now();
    let frame = 0;
    const draw = () => {
      const t = (performance.now() - start) / 1000;
      material.uniforms.uTime.value = t;
      if (!drag && !still) target.y += 0.0008;
      tilt.x += (mouse.y * 0.12 - tilt.x) * 0.05;
      tilt.y += (mouse.x * 0.12 - tilt.y) * 0.05;
      points.rotation.x += (target.x + tilt.x - points.rotation.x) * 0.1;
      points.rotation.y += (target.y + tilt.y - points.rotation.y) * 0.1;
      camera.position.x = Math.sin(t * 0.1) * 0.2;
      camera.position.y = Math.cos(t * 0.15) * 0.2;
      camera.lookAt(scene.position);
      renderer.render(scene, camera);
      frame = requestAnimationFrame(draw);
    };
    draw();

    return () => {
      cancelAnimationFrame(frame);
      observer.disconnect();
      canvas.removeEventListener('pointerdown', onDown);
      removeEventListener('pointermove', onMove);
      removeEventListener('pointerup', onUp);
      geometry.dispose();
      material.dispose();
      renderer.dispose();
    };
  }, [colors, count, still]);

  return <canvas ref={ref} className="galaxy" aria-hidden="true" />;
}
