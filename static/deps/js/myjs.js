
document.addEventListener('DOMContentLoaded', function () {
  const input = document.getElementById('id_delivery_address');
  const suggestionsBox = document.getElementById('suggestions');

  let timeout = null;

  input.addEventListener('input', function () {
    clearTimeout(timeout);
    const query = input.value.trim();
    if (query.length < 3) {
      suggestionsBox.innerHTML = '';
      return;
    }

    timeout = setTimeout(() => {
      fetch(`https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(query)}&addressdetails=1&limit=5`)
        .then(response => response.json())
        .then(data => {
          suggestionsBox.innerHTML = '';
          data.forEach(item => {
            const option = document.createElement('a');
            option.classList.add('list-group-item', 'list-group-item-action');
            option.textContent = item.display_name;
            option.addEventListener('click', () => {
              input.value = item.display_name;
              suggestionsBox.innerHTML = '';
            });
            suggestionsBox.appendChild(option);
          });
        });
    }, 300); // задержка для debounce
  });

  // скрыть подсказки при потере фокуса
  input.addEventListener('blur', () => {
    setTimeout(() => { suggestionsBox.innerHTML = ''; }, 200);
  });


  //   const input_phone = document.querySelector("#id_phone_number");
  //   const iti = window.intlTelInput(input_phone, {
  //     initialCountry: "ru",
  //     preferredCountries: ["ru", "kz", "ua", "by"],
  //     separateDialCode: true,
  //     utilsScript: "https://cdn.jsdelivr.net/npm/intl-tel-input@17/build/js/utils.js",
  //   });

  //   // Подменяем значение перед отправкой формы
  //   document.getElementById('create_order_form').addEventListener('submit', function (event) {
  //     if (!iti.isValidNumber()) {
  //       document.getElementById('phone_number_error').style.display = 'block';
  //       event.preventDefault();
  //       return;
  //     }

  //     document.getElementById('phone_number_error').style.display = 'none';
  //     // Заменяем значение input на полный международный номер
  //     input_phone.value = iti.getNumber();  // E.164 формат: +79991234567
  //   });

  const input_phone = document.querySelector('#id_phone_number');

  const iti = intlTelInput(input_phone, {
    initialCountry: 'ru',
    preferredCountries: ['ru', 'kz', 'ua', 'by'],
    separateDialCode: true,
    nationalMode: true,
    utilsScript: 'https://cdn.jsdelivr.net/npm/intl-tel-input@17/build/js/utils.js'
  });

  let mask;                      // одна-единственная маска

  function applyMask() {
    // новый шаблон: "+0 000 000-00-00" и т.п.
    const pattern = input_phone.placeholder.replace(/\d/g, '0');

    // 1-й запуск — просто создаём маску
    if (!mask) {
      mask = IMask(input_phone, {
        mask: pattern,
        lazy: false,
        placeholderChar: '_'
      });
      return;
    }

    // если шаблон не поменялся — ничего не делаем
    if (mask.mask === pattern) return;

    // запоминаем позицию курсора
    const pos = input_phone.selectionStart;

    // меняем маску «на лету» (IMask сохранит введённые цифры)
    mask.updateOptions({ mask: pattern });

    // возвращаем курсор на прежнее место
    setTimeout(() => input_phone.setSelectionRange(pos, pos), 0);
  }

  // маска при загрузке и при смене страны
  applyMask();
  input_phone.addEventListener('countrychange', applyMask);

  // валидация при уходе с поля
  input_phone.addEventListener('blur', () => {
    const err = document.getElementById('phone_number_error');
    err.style.display =
      input_phone.value.trim() && !iti.isValidNumber() ? 'block' : 'none';
  });



});


// выбор размера
$(document).on("click", ".variant-option:not([disabled])", function () {
  const variantId = $(this).data("variant-id");
  const productId = $(this).data("product-id");

  $(".variant-option").removeClass("active");
  $(this).addClass("active");

  $.get("/cart/get-button/", { variant_id: variantId }, function (data) {
      const $block = $(`.product-cart-block[data-product-id="${productId}"]`);
      $block.html(data.html);                                   // кнопка
      console.log(data);
      // показываем stock
      const $stock = $("#variant-stock");
      if (data.stock <= 0)        $stock.text("Нет в наличии");
      else if (data.stock < 10)   $stock.text(`Осталось ${data.stock} шт.`);
      else                        $stock.text(`В наличии: ${data.stock}`);

      // if(data.var_price) {
      const $variant_price = $("#variant-price");
      $variant_price.html(`<p class="card-text" id="variant-price">Цена: <strong>${data.var_price} ₽</strong></p`);
      // }


      // бейдж на выбранной кнопке
      $(`.cart-qty-badge[data-variant-id="${variantId}"]`)
          .text(data.qty_in_cart || "");

      // если qty_in_cart == stock → disable "+"
     if (data.can_increment) {
        $(`.product-cart-block[data-product-id="${data.product_id}"] .increment`)
            .removeClass("disabled");
      }
  });
});

// toast при попытке превысить остаток
$(document).on("click", ".increment.disabled", function () {
  alert("Все товары этого размера уже в корзине.");
  return false;
});
