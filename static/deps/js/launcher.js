// static/deps/js/launcher.js
(function () {
  const modal = document.getElementById('exampleModalAR');
  if (!modal) return;

  modal.addEventListener('shown.bs.modal', () => {
    if (!document.getElementById('ar-script-loaded')) {
      const dataEl = document.getElementById('ar-model-data');
      if (!dataEl) {
        console.error('❌ Не найден #ar-model-data');
        return;
      }

      const script = document.createElement('script');
      script.type = 'module';
      script.id = 'ar-script-loaded';
      script.src = '/static/deps/js/ar-view.js';

      script.setAttribute('data-model-url', dataEl.dataset.modelUrl || '');
    //   script.setAttribute('data-has-textures', dataEl.dataset.hasTextures || 'false');
      script.setAttribute('data-base-color', dataEl.dataset.baseColor || '');
      script.setAttribute('data-model-scale', dataEl.dataset.modelScale || '');
    //   script.setAttribute('data-model-position', dataEl.dataset.modelPosition || '{}');
    //   script.setAttribute('data-model-scale', dataEl.dataset.modelScale || '{}');

      
        // script.setAttribute('data-diffuse-map', dataEl.dataset.diffuseMap || '');
        // script.setAttribute('data-normal-map', dataEl.dataset.normalMap || '');
      

      document.body.appendChild(script);
      console.log('🔗 ar-view.js injected');
    }
  });
})();

