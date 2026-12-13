---
name: threejs-3d
description: Use when building or debugging 3D graphics on the web with Three.js or React Three Fiber — scenes, cameras, lighting, materials, GLTF models, instancing, shaders, animation loops, or performance. Triggers include "three.js", "react three fiber", "r3f", "3d scene", "webgl", "gltf", "instanced mesh", "shader", or "3d landing page".
---

# Three.js / React Three Fiber

## Baseline scene

```js
import * as THREE from "three";

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.1, 1000);
camera.position.set(0, 2, 6);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const geometry = new THREE.BoxGeometry();
const material = new THREE.MeshStandardMaterial({ color: 0x88ccff });
scene.add(new THREE.Mesh(geometry, material));
scene.add(new THREE.HemisphereLight(0xffffff, 0x222233, 2));

renderer.setAnimationLoop(() => renderer.render(scene, camera));

addEventListener("resize", () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
```

Use `setAnimationLoop` (not a manual `requestAnimationFrame` loop) so WebXR and
the renderer own the loop.

## Performance rules

1. **Draw calls are the budget.** Merge static geometry or use `InstancedMesh`
   for repeated objects; one `InstancedMesh` is one draw call.
2. Cap pixel ratio at 2; lower it on mobile.
3. Reuse geometries/materials; do not allocate in the render loop.
4. Use `MeshStandardMaterial` sparingly on low-end GPUs; prefer `MeshLambertMaterial`
   or baked lighting for large scenes.
5. Compress models (Draco/Meshopt) and textures (KTX2); lazy-load with `GLTFLoader`.
6. Pause rendering when the tab is hidden (`document.hidden`).

## Instancing

```js
const mesh = new THREE.InstancedMesh(geometry, material, count);
const matrix = new THREE.Matrix4();
for (let i = 0; i < count; i++) {
  matrix.makeTranslation(x[i], y[i], z[i]);
  mesh.setMatrixAt(i, matrix);
}
mesh.instanceMatrix.needsUpdate = true;
```

After removing an `InstancedMesh`, call `mesh.dispose()` **and** dispose its
geometry and material separately — removing from the scene does not free GPU memory.

## React Three Fiber

```jsx
<Canvas camera={{ position: [0, 2, 6], fov: 50 }} dpr={[1, 2]}>
  <ambientLight intensity={0.4} />
  <directionalLight position={[5, 10, 5]} intensity={1.5} />
  <Model url="/model.glb" />
  <OrbitControls />
</Canvas>
```

- Use `useFrame` for per-frame work, `useMemo` for geometry/materials.
- Load models with `useGLTF` and clone with `SkeletonUtils.clone` for skinned meshes.
- Dispose created resources in `useEffect` cleanup.
- Keep state out of the frame loop; mutate refs, not React state.

## Debug checklist

- Black screen: camera inside geometry, no light, wrong renderer size, or color space.
- Model invisible: scale (GLTF is often meters), frustum culling, or missing DRACO decoder.
- Low FPS: count draw calls (`renderer.info.render.calls`), then instance/merge.
- Blurry: `setPixelRatio`, canvas CSS size vs drawing buffer, texture anisotropy.
