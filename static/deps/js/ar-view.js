import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';


async function initAR() {
    const videoElement = document.getElementById('video');
    const container = document.getElementById('container');
    const toggleBtn = document.getElementById('togglePoints');
    

    const scriptTag = document.getElementById('ar-script-loaded');

    const modelUrl = scriptTag.dataset.modelUrl;
    const baseColor = scriptTag.dataset.baseColor;
    const position = JSON.parse(
        document.getElementById('model-position-json').textContent
    );
     const rotation = JSON.parse(
        document.getElementById('model-rotation-json').textContent
    );
    const modelScale = scriptTag.dataset.modelScale

    console.log(modelScale)



    console.log({ videoElement, container, toggleBtn, modelUrl });  // DEBUG

    if (!videoElement || !container || !toggleBtn || !modelUrl) {
        console.error('❌ Не хватает DOM-элементов');
        return;
    }

    /* --- startCamera --- */
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: 'user', width: 640, height: 480 }
        });
        videoElement.srcObject = stream;
        await videoElement.play();
        console.log('✅ Камера запущена');
    } catch (err) {
        console.error('❌ Камера недоступна', err);
        return;
    }

    const videoWidth = container.clientWidth;
    const videoHeight = container.clientHeight;

    // Сцена и камера
    const scene = new THREE.Scene();
    const camera = new THREE.OrthographicCamera(videoWidth, 0, 0, videoHeight, -1000, 1000);
    camera.position.z = 1;

    const renderer = new THREE.WebGLRenderer({ alpha: true });
    renderer.setSize(videoWidth, videoHeight);
    container.appendChild(renderer.domElement);

    // Точки лица
    const facePoints = [];
    for (let i = 0; i < 468; i++) {
        const point = new THREE.Mesh(
            new THREE.SphereGeometry(2, 8, 8),
            new THREE.MeshBasicMaterial({ color: i === 10 ? 0x00ff00 : 0xffff00 })
        );
        point.visible = false;
        scene.add(point);
        facePoints.push(point);
    }

    // освещение
    // Создаём новое освещение
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);  // Более яркий общий свет
    scene.add(ambientLight);

    const directionalLight = new THREE.DirectionalLight(0xffffff, 2.5);  // Ещё ярче
    directionalLight.position.set(5, 8, 6);  // Выше и спереди для равномерного освещения
    scene.add(directionalLight);

    const fillLight = new THREE.DirectionalLight(0xffffff, 1.0);  // Усиленный заполняющий свет
    fillLight.position.set(-3, 2, -4);  // Слева и сзади
    scene.add(fillLight);

    // Обновляем рендеринг
    renderer.render(scene, camera);

    const holistic = new Holistic({
        locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/holistic@0.5.1675471629/${file}`,
    });
    holistic.setOptions({
        modelComplexity: 1,
        minDetectionConfidence: 0.5,
        minTrackingConfidence: 0.5,
    });

    let showPoints = false;
    toggleBtn.addEventListener('click', () => {
        showPoints = !showPoints;
        facePoints.forEach(p => p.visible = showPoints);
        if (hat) hat.visible = true;
    });

    // Шляпа
    let hatGroup = new THREE.Group();
    let hat;

    const loader = new GLTFLoader();
    loader.load(modelUrl, (gltf) => {
        hat = gltf.scene;

       
        //

        hat.position.set(0, 0, position.z ?? -40);
        hat.rotation.y = rotation.y;
        
        hatGroup.add(hat);
        hatGroup.visible = false;
        scene.add(hatGroup);
    });

    holistic.onResults((results) => {
        if (!results.faceLandmarks) return;

        results.faceLandmarks.forEach((landmark, i) => {
            const x = landmark.x * videoWidth;
            const y = landmark.y * videoHeight;
            const z = -landmark.z * 300;

            if (facePoints[i]) {
                facePoints[i].position.set(x, y, z);
                facePoints[i].visible = showPoints;
            }
        });

        if (hatGroup && hat) {
            const left = results.faceLandmarks[234];
            const right = results.faceLandmarks[454];
            const center = results.faceLandmarks[10];

            const x = center.x * videoWidth;
            const y = center.y * videoHeight + position.y;
            const z = -center.z * 300;

            hatGroup.position.set(x, y, z);

            const dx = left.x - right.x;
            const dy = right.y - left.y;
            const angleZ = Math.atan2(dy, dx);

            const dX = right.x - left.x;
            const dZy = right.z - left.z;
            const angleY = Math.atan2(dZy, dX);

            const angleX = (left.y + right.y) / 2 - center.y;
            const headTiltX = angleX * 0.2;

            hatGroup.rotation.set(rotation.x, angleY, -angleZ);
            hatGroup.visible = true;

            const distX = right.x - left.x;
            const distY = right.y - left.y;
            const distZ = right.z - left.z;

            const distance = Math.sqrt(distX ** 2 + distY ** 2 + distZ ** 2);
            hat.scale.setScalar(distance * videoWidth / videoHeight * modelScale);
            // console.log( distance * videoWidth / videoHeight * hat.scale.x);
        }
    });

    const cameraUtils = new window.Camera(videoElement, {
        onFrame: async () => {
            await holistic.send({ image: videoElement });
        },
        width: 640,
        height: 480,
    });
    cameraUtils.start();

    renderer.setAnimationLoop(() => {
        renderer.render(scene, camera);
    });
}
/* --- вызываем сразу, если DOM уже готов, иначе ждём --- */
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initAR);
} else {
    initAR();              // DOM уже есть, модалка уже открыта
}

console.log('📦 ar-view.js loaded');
