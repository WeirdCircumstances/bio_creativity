import * as THREE from 'three';
import {Box3, Vector3} from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';

let model = null;
let autoRotateTimeout = null;

window.addEventListener('load', init, false);
window.addEventListener('htmx:afterSettle', init, false);

function init() {
    const container = document.getElementById('model-container');

    if (!container) {
        console.error("Kein #model-container gefunden!");
        return;
    }

    if (container.dataset.modelInitialized) {
        console.warn("Modell bereits initialisiert.");
        return;
    }

    container.dataset.modelInitialized = "true";

    // Setup
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, container.clientWidth / container.clientHeight, 0.1, 1000);

    const renderer = new THREE.WebGLRenderer({antialias: true, alpha: true});
    renderer.setSize(container.clientWidth, container.clientHeight);
    container.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 1.0;

    // Rotation bei Interaktion pausieren
    function pauseAutoRotate() {
        if (autoRotateTimeout) {
            clearTimeout(autoRotateTimeout);
        }
        controls.autoRotate = false;
        autoRotateTimeout = setTimeout(() => {
            controls.autoRotate = true;
        }, 3000);
    }

    renderer.domElement.addEventListener('mousedown', pauseAutoRotate);
    renderer.domElement.addEventListener('wheel', pauseAutoRotate);
    renderer.domElement.addEventListener('touchstart', pauseAutoRotate);

    // Licht
    const ambientLight = new THREE.AmbientLight(0xffffff, 3.0);
    scene.add(ambientLight);
    scene.background = new THREE.Color(0xcfcfcf);

    // Modell laden
    const loader = new GLTFLoader();
    loader.load('/static/models/scan/Wolpertinger-v5.glb', function (gltf) {
        model = gltf.scene;
        model.scale.set(2, 2, 2);
        scene.add(model);

        // Mittelpunkt berechnen
        const box = new Box3().setFromObject(model);
        const center = new Vector3();
        box.getCenter(center);
        model.position.sub(center);

        // Kamera dynamisch setzen
        const size = box.getSize(new Vector3()).length();
        camera.position.set(0, 0, size * 1.0);
        camera.lookAt(0, 0, 0);
        camera.updateProjectionMatrix();

        // OrbitControls auf das Modell zentrieren
        controls.target.set(0, 0, 0);
        controls.update();

    }, undefined, function (error) {
        console.error("Fehler beim Laden des Modells:", error);
    });

    // Animation
    function animate() {
        requestAnimationFrame(animate);
        controls.update();
        renderer.render(scene, camera);
    }

    animate();
}