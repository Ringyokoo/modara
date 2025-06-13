import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';


async function initAR() {
    const videoElement = document.getElementById('video');
    const container = document.getElementById('container');
    const toggleBtn = document.getElementById('togglePoints');


    const scriptTag = document.getElementById('ar-script-loaded');

    const modelUrl = scriptTag.dataset.modelUrl;
    const subcategory = scriptTag.dataset.productSubcategory;

    const position = JSON.parse(
        document.getElementById('model-position-json').textContent
    );
    const rotation = JSON.parse(
        document.getElementById('model-rotation-json').textContent
    );
    const modelScale = scriptTag.dataset.modelScale
    console.log(subcategory)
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
    renderer.setPixelRatio(window.devicePixelRatio);   // сглаживание
renderer.shadowMap.enabled = true;                 // тени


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
scene.add(new THREE.AmbientLight(0xffffff, 0.5));  // мягкий общий свет

const mainLight = new THREE.DirectionalLight(0xffffff, 1.5);
mainLight.position.set(0, 2, 3);
mainLight.castShadow = true;
scene.add(mainLight);

// Дополнительные fill-light по бокам:
const sideLight1 = new THREE.DirectionalLight(0xffffff, 0.5);
sideLight1.position.set(-3, 1, -2);
scene.add(sideLight1);

const sideLight2 = new THREE.DirectionalLight(0xffffff, 0.5);
sideLight2.position.set(3, 1, -2);
scene.add(sideLight2);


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
        if (modelD) modelD.visible = true;
    });

    // Шляпа
    let modelDGroup = new THREE.Group();
    let leftEarring = new THREE.Group();
    let rightEarring = new THREE.Group();
    let modelD;


    const loader = new GLTFLoader();
    loader.load(modelUrl, (gltf) => {
        modelD = gltf.scene;

        modelD.position.set(0, 0, position.z ?? -40);
        modelD.rotation.y = rotation.y;

        modelD.traverse((child) => {
    if (child.isMesh) {
        child.geometry.computeVertexNormals();

        if (!child.material.isMeshStandardMaterial) {
            child.material = new THREE.MeshStandardMaterial({
                color: 0xffffff,
                metalness: 0.2,
                roughness: 0.5
            });
        }

        child.castShadow = true;
        child.receiveShadow = true;
    }
});

        if (subcategory === "Серьги") {
            const leftClone = modelD.clone(true);
            const rightClone = modelD.clone(true);

            leftEarring = new THREE.Group();
            rightEarring = new THREE.Group();

            leftEarring.add(leftClone);
            rightEarring.add(rightClone);

            leftEarring.visible = false;
            rightEarring.visible = false;

            scene.add(leftEarring);
            scene.add(rightEarring);
        } else {
            modelDGroup.add(modelD);
            modelDGroup.visible = false;
            scene.add(modelDGroup);
        }
    });

    holistic.onResults((results) => {
        if (!results.faceLandmarks && !results.rightHandLandmarks) return;

        if (results.faceLandmarks) {
            results.faceLandmarks.forEach((landmark, i) => {
                const x = landmark.x * videoWidth;
                const y = landmark.y * videoHeight;
                const z = -landmark.z * 300;

                if (facePoints[i]) {
                    facePoints[i].position.set(x, y, z);
                    facePoints[i].visible = showPoints;
                }
            });
        }

        if (modelDGroup && modelD) {
            let left, right, center;

            if (subcategory == "Головные уборы") {
                left = results.faceLandmarks[234];
                right = results.faceLandmarks[454];
                center = results.faceLandmarks[10];
            } else if (subcategory == "Очки") {

                left = results.faceLandmarks[33];    // внешний угол левого глаза
                right = results.faceLandmarks[263];  // внешний угол правого глаза
                center = results.faceLandmarks[168]; // переносица
            }
            if (subcategory == "Головные уборы" || subcategory == "Очки") {


                const x = center.x * videoWidth;
                const y = center.y * videoHeight + position.y;
                const z = -center.z * 300;

                modelDGroup.position.set(x, y, z);

                const dx = left.x - right.x;
                const dy = right.y - left.y;
                const angleZ = Math.atan2(dy, dx);

                const dX = right.x - left.x;
                const dZy = right.z - left.z;
                const angleY = Math.atan2(dZy, dX);

                const angleX = (left.y + right.y) / 2 - center.y;
                const headTiltX = angleX * 0.2;

                modelDGroup.rotation.set(rotation.x, angleY, -angleZ);
                modelDGroup.visible = true;

                const distX = right.x - left.x;
                const distY = right.y - left.y;
                const distZ = right.z - left.z;

                const distance = Math.sqrt(distX ** 2 + distY ** 2 + distZ ** 2);
                modelD.scale.setScalar(distance * videoWidth / videoHeight * modelScale);
                // console.log( distance * videoWidth / videoHeight * modelD.scale.x);
            }
            else if (subcategory === "Часы") {
                const wrist = results.rightHandLandmarks?.[0];
                const index = results.rightHandLandmarks?.[5];

                if (wrist && index) {
                    const x = wrist.x * videoWidth;
                    const y = wrist.y * videoHeight + position.y;
                    const z = -wrist.z * 300;

                    modelDGroup.position.set(x, y, z);

                    const dx = index.x - wrist.x;
                    const dy = index.y - wrist.y;
                    const angleZ = Math.atan2(dy, dx);

                    modelDGroup.rotation.set(rotation.x, rotation.y, angleZ);

                    const dist = Math.sqrt(
                        (wrist.x - index.x) ** 2 +
                        (wrist.y - index.y) ** 2 +
                        (wrist.z - index.z) ** 2
                    );
                    modelD.scale.setScalar(dist * videoWidth * modelScale);
                    modelDGroup.visible = true;
                }

            } else if (subcategory === "Серьги") {
                const leftEar = results.faceLandmarks[234];
                const rightEar = results.faceLandmarks[454];

                if (!leftEarring || !rightEarring || !leftEar || !rightEar) return;

                // leftEarring.visible = (leftEar.visibility ?? 1) > 0.5;
                // rightEarring.visible = (rightEar.visibility ?? 1) > 0.5;

                const lx = leftEar.x * videoWidth;
                const ly = leftEar.y * videoHeight;
                const lz = -leftEar.z * 300;

                const rx = rightEar.x * videoWidth;
                const ry = rightEar.y * videoHeight;
                const rz = -rightEar.z * 300;

                leftEarring.position.set(lx + position.x, ly + position.y, lz + position.z);
                rightEarring.position.set(rx + position.x, ry + position.y, rz + position.z);

                const dx = leftEar.x - rightEar.x;
                const dy = rightEar.y - leftEar.y;
                const angleZ = Math.atan2(dy, dx);

                const dX = rightEar.x - leftEar.x;
                const dZy = rightEar.z - leftEar.z;
                const angleY = Math.atan2(dZy, dX);

                leftEarring.rotation.set(rotation.x, angleY, -angleZ);
                rightEarring.rotation.set(rotation.x, angleY, -angleZ);

                const distX = rightEar.x - leftEar.x;
                const distY = rightEar.y - leftEar.y;
                const distZ = rightEar.z - leftEar.z;

                const distance = Math.sqrt(distX ** 2 + distY ** 2 + distZ ** 2);
                leftEarring.scale.setScalar(distance * videoWidth / videoHeight * modelScale);
                rightEarring.scale.setScalar(distance * videoWidth / videoHeight * modelScale);
               

                leftEarring.visible = angleY > -0.3;   // видно левое ухо
                rightEarring.visible = angleY < 0.3;   // видно правое ухо

            }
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

document.getElementById('close-modal-btn').addEventListener('click', () => {
    const video = document.getElementById('video');
    const stream = video?.srcObject;

    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        video.srcObject = null;
        console.log('📷 Камера остановлена');
    }

    // Закрытие модального окна вручную
    const modalEl = document.querySelector('#yourModalId'); // ← поменяй на свой ID
    const modal = bootstrap.Modal.getInstance(modalEl);
    if (modal) modal.hide();
});


console.log('📦 ar-view.js loaded');