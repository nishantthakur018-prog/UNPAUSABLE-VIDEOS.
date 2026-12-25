# physics_r3f: real physics for BRAINQUAKE scenes

@react-three/rapier 2.2 (Rapier physics engine for React Three Fiber 9, React 19, three 0.188).
Installed 26 Dec 2026 at Nishant's request (https://github.com/pmndrs/react-three-rapier).

- `npm install` then `npx esbuild src/main.jsx --bundle --format=iife --jsx=automatic --outfile=lib/app.js`
- `node smoke.mjs` runs it headless in Playwright and prints the ball's height over 3 s (expected: 4.00 -> ~0.50 = it landed).
- src/main.jsx is the smoke test: one ball dropping on a floor in the BRAINQUAKE colours.

Note: our other film projects (BRAINQUAKE_2027*, threejs_cel) are plain three.js without React. For physics there,
use the engine directly (`@dimforge/rapier3d-compat`) instead of this React wrapper.
For video frames, step the physics with a fixed timestep (`<Physics timeStep={1/30}>` + frame-by-frame capture),
so every render gives the same motion.
