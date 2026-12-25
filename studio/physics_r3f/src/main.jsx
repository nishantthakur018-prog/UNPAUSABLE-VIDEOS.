import React, { useRef } from "react";
import { createRoot } from "react-dom/client";
import { Canvas, useFrame } from "@react-three/fiber";
import { Physics, RigidBody } from "@react-three/rapier";

// Smoke test: a cyan ball drops onto a floor. window.__ballY reports its height for the check.
function Ball() {
  const ref = useRef();
  useFrame(() => { if (ref.current) window.__ballY = ref.current.translation().y; });
  return (
    <RigidBody ref={ref} colliders="ball" position={[0, 4, 0]} restitution={0.6}>
      <mesh><sphereGeometry args={[0.5, 32, 32]} /><meshStandardMaterial color="#35D9E8" /></mesh>
    </RigidBody>
  );
}

createRoot(document.getElementById("root")).render(
  <Canvas camera={{ position: [0, 3, 8] }} style={{ background: "#080B12" }}>
    <ambientLight intensity={0.5} /><directionalLight position={[3, 5, 2]} />
    <Physics>
      <Ball />
      <RigidBody type="fixed"><mesh position={[0, -0.25, 0]}><boxGeometry args={[8, 0.5, 8]} /><meshStandardMaterial color="#8667FF" /></mesh></RigidBody>
    </Physics>
  </Canvas>
);
