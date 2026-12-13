let THREE;
try {
  THREE = await import('https://cdn.jsdelivr.net/npm/three@0.180.0/build/three.module.js');
} catch (error) {
  // The CDN is optional; the static hero remains available offline.
}

const canvas = document.querySelector('[data-hero-3d]');
const hero = canvas?.closest('.hero');
if (!canvas || !hero || !THREE) {
  // The rest of the portfolio remains fully usable without this enhancement.
} else {
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let renderer;

  try {
    renderer = new THREE.WebGLRenderer({
      canvas,
      alpha: true,
      antialias: true,
      powerPreference: 'low-power'
    });
  } catch (error) {
    // WebGL may be unavailable or disabled; keep the static hero unchanged.
  }

  if (renderer) {
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 40);
    camera.position.set(0, 0, 7.8);

    const field = new THREE.Group();
    scene.add(field);

    const coreGeometry = new THREE.IcosahedronGeometry(1.22, 2);
    const coreEdges = new THREE.EdgesGeometry(coreGeometry);
    const core = new THREE.LineSegments(
      coreEdges,
      new THREE.LineBasicMaterial({ color: 0xc23000, transparent: true, opacity: 0.58 })
    );
    field.add(core);

    const inner = new THREE.Mesh(
      new THREE.IcosahedronGeometry(0.76, 1),
      new THREE.MeshBasicMaterial({
        color: 0x121212,
        wireframe: true,
        transparent: true,
        opacity: 0.14
      })
    );
    field.add(inner);

    const orbitMaterial = new THREE.MeshBasicMaterial({
      color: 0x121212,
      wireframe: true,
      transparent: true,
      opacity: 0.18
    });
    const orbitA = new THREE.Mesh(new THREE.TorusGeometry(1.72, 0.004, 4, 112), orbitMaterial);
    orbitA.rotation.set(0.92, 0.28, 0.18);
    field.add(orbitA);

    const orbitB = new THREE.Mesh(
      new THREE.TorusGeometry(1.48, 0.003, 4, 112),
      new THREE.MeshBasicMaterial({ color: 0xc23000, transparent: true, opacity: 0.34 })
    );
    orbitB.rotation.set(0.18, 1.08, 0.72);
    field.add(orbitB);

    const nodeGeometry = new THREE.SphereGeometry(0.035, 8, 8);
    const nodeMaterial = new THREE.MeshBasicMaterial({ color: 0xc23000 });
    const nodePositions = [
      [0, 1.22, 0], [1.05, 0.61, 0.5], [1.05, -0.61, -0.5],
      [0, -1.22, 0], [-1.05, -0.61, 0.5], [-1.05, 0.61, -0.5],
      [0.55, 0, 1.08], [-0.55, 0, -1.08]
    ];
    nodePositions.forEach(([x, y, z]) => {
      const node = new THREE.Mesh(nodeGeometry, nodeMaterial);
      node.position.set(x, y, z);
      field.add(node);
    });

    const particlePositions = new Float32Array(72 * 3);
    for (let i = 0; i < 72; i += 1) {
      const radius = 2.05 + Math.random() * 1.15;
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(2 * Math.random() - 1);
      particlePositions[i * 3] = radius * Math.sin(phi) * Math.cos(theta);
      particlePositions[i * 3 + 1] = radius * Math.sin(phi) * Math.sin(theta);
      particlePositions[i * 3 + 2] = radius * Math.cos(phi);
    }
    const particleGeometry = new THREE.BufferGeometry();
    particleGeometry.setAttribute('position', new THREE.BufferAttribute(particlePositions, 3));
    const particles = new THREE.Points(
      particleGeometry,
      new THREE.PointsMaterial({ color: 0x575652, size: 0.018, transparent: true, opacity: 0.48 })
    );
    field.add(particles);

    let width = 0;
    let height = 0;
    let frameId = 0;
    let lastFrame = 0;
    let pointerX = 0;
    let pointerY = 0;
    let targetX = 0;
    let targetY = 0;

    const resize = () => {
      const bounds = hero.getBoundingClientRect();
      width = Math.max(1, bounds.width);
      height = Math.max(1, bounds.height);
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
      renderer.setSize(width, height, false);
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
      field.position.x = Math.min(2.65, Math.max(0.72, (width / height) * 1.55));
      field.position.y = width < 640 ? 0.35 : 0.05;
      camera.position.set(field.position.x, field.position.y, 7.8);
      camera.lookAt(field.position);
      render();
    };

    const render = () => renderer.render(scene, camera);

    const animate = (time) => {
      frameId = 0;
      if (document.hidden || reducedMotion.matches) return;
      if (time - lastFrame >= 33) {
        lastFrame = time;
        pointerX += (targetX - pointerX) * 0.035;
        pointerY += (targetY - pointerY) * 0.035;
        field.rotation.y += 0.0018;
        field.rotation.x += 0.0008;
        camera.position.x = field.position.x + pointerX * 0.12;
        camera.position.y = field.position.y + pointerY * 0.08;
        camera.lookAt(field.position);
        orbitA.rotation.z += 0.0005;
        orbitB.rotation.x -= 0.00035;
        render();
      }
      frameId = window.requestAnimationFrame(animate);
    };

    const start = () => {
      if (!frameId && !reducedMotion.matches && !document.hidden) {
        frameId = window.requestAnimationFrame(animate);
      }
    };

    const stop = () => {
      if (frameId) window.cancelAnimationFrame(frameId);
      frameId = 0;
    };

    hero.addEventListener('pointermove', (event) => {
      if (event.pointerType === 'touch') return;
      const bounds = hero.getBoundingClientRect();
      targetX = ((event.clientX - bounds.left) / bounds.width - 0.5) * 2;
      targetY = ((event.clientY - bounds.top) / bounds.height - 0.5) * 2;
    }, { passive: true });

    hero.addEventListener('pointerleave', () => {
      targetX = 0;
      targetY = 0;
    }, { passive: true });

    document.addEventListener('visibilitychange', () => {
      if (document.hidden) stop();
      else start();
    });

    reducedMotion.addEventListener('change', () => {
      if (reducedMotion.matches) {
        stop();
        render();
      } else {
        start();
      }
    });

    if ('ResizeObserver' in window) {
      const resizeObserver = new ResizeObserver(resize);
      resizeObserver.observe(hero);
    } else {
      window.addEventListener('resize', resize, { passive: true });
    }

    resize();
    if (!reducedMotion.matches) start();
  }
}
