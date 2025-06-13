// Когда html документ готов (прорисован)
$(document).ready(function () {
    // берем в переменную элемент разметки с id jq-notification для оповещений от ajax
    var successMessage = $("#jq-notification");

    // клик по .add-to-cart
    $(document).on("click", ".add-to-cart:not([disabled])", function (e) {
        e.preventDefault();

        const product_id = $(this).data("product-id");
        const variant_id = $(this).data("variant-id");
        const add_to_cart_url = $(this).data("url");   // ← вот так!

        // ✅ проверка: размер не выбран Сомнительная хуйня
        if ($(".variant-option").length && !variant_id) {
            successMessage.html("<span class='text-danger'>Выберите размер</span>");
            successMessage.fadeIn(400);
            setTimeout(function () {
                successMessage.fadeOut(400);
            }, 3000);
            return;  // ⛔ прерываем
        }

        $.ajax({
            type: "POST",
            url: add_to_cart_url,
            data: {
                product_id: product_id,
                variant_id: variant_id,
                csrfmiddlewaretoken: $("[name=csrfmiddlewaretoken]").val(),
            },
            success: function (data) {

                // подменили блок с кнопкой:
                const $block = $(`.product-cart-block[data-product-id="${product_id}"]`);
                $block.html(data.cart_item_button_html);

                // Сообщение
                successMessage.html(data.message);
                successMessage.fadeIn(400);
                // Через 7сек убираем сообщение
                setTimeout(function () {
                    successMessage.fadeOut(400);
                }, 3000);

                updateVariantBadge(data.variant_id, data.qty_in_cart);
                $("#goods-in-cart-count").text(data.total_qty);

                // ───── бейдж размера ────────────────────────────────
                const $badge = $(`.cart-qty-badge[data-variant-id="${data.variant_id}"]`);

                if ($badge.length) {
                    // бейдж уже есть → просто обновили число
                    $badge.text(data.qty_in_cart);
                } else if (data.qty_in_cart > 0) {
                    // бейджа нет → вставляем новый в кнопку-с-размером
                    $(`.variant-option[data-variant-id="${data.variant_id}"]`)
                        .append(
                            `<span class="cart-qty-badge ms-1" data-variant-id="${data.variant_id}">
                            ${data.qty_in_cart}
                        </span>`
                        );
                }

                if (data.can_increment === false) {
                    $(`button.increment[data-cart-id="${data.cart_id}"]`)
                        .addClass("disabled");
                } else {
                    $(`button.increment[data-cart-id="${data.cart_id}"]`)
                        .removeClass("disabled");
                }

                // Обновляем содержимое корзины
                $("#cart-items-container").html(data.cart_items_html);

            },

            error: function (data) {
                console.log("Ошибка при добавлении товара в корзину");
            },
        });
    });

    // Обновляем бейдж у размера
    function updateVariantBadge(variantId, qty) {
        const $badge = $(`.cart-qty-badge[data-variant-id="${variantId}"]`);
        if (qty > 0) {
            $badge.text(qty).removeClass("d-none");
        } else {
            $badge.text("").addClass("d-none");
        }
    }



    // Ловим собыитие клика по кнопке удалить товар из корзины
    $(document).on("click", ".remove-from-cart", function (e) {
        // Блокируем его базовое действие
        e.preventDefault();

        // Берем элемент счетчика в значке корзины и берем оттуда значение
        var goodsInCartCount = $("#goods-in-cart-count");

        // Получаем id корзины из атрибута data-cart-id
        var cart_id = $(this).data("cart-id");
        // Из атрибута href берем ссылку на контроллер django
        var remove_from_cart = $(this).attr("href");

        // делаем post запрос через ajax не перезагружая страницу
        $.ajax({

            type: "POST",
            url: remove_from_cart,
            data: {
                cart_id: cart_id,
                csrfmiddlewaretoken: $("[name=csrfmiddlewaretoken]").val(),
            },
            success: function (data) {
                // Сообщение
                successMessage.html(data.message);
                successMessage.fadeIn(400);
                // Через 7сек убираем сообщение
                setTimeout(function () {
                    successMessage.fadeOut(400);
                }, 3000);


                // убрать бейдж
                $(`.cart-qty-badge[data-variant-id="${data.variant_id}"]`).text("");

                updateVariantBadge(data.variant_id, 0);
                $("#goods-in-cart-count").text(data.total_qty);

                // Обновляем корзину
                $("#cart-items-container").html(data.cart_items_html);

                // 🔥 Надёжно используем возвращённый product_id
                const productId = data.product_id;
                $(`.product-cart-block[data-product-id="${productId}"]`).html(data.cart_item_button_html);

            },

            error: function (data) {
                console.log("Ошибка при добавлении товара в корзину");
            },
        });
    });




    // Теперь + - количества товара 
    // Обработчик события для уменьшения значения
    $(document).on("click", ".decrement", function () {
        // Берем ссылку на контроллер django из атрибута data-cart-change-url
        var url = $(this).data("cart-change-url");
        // Берем id корзины из атрибута data-cart-id
        var cartID = $(this).data("cart-id");
        // Ищем ближайшеий input с количеством 
        var $input = $(this).closest('.input-group').find('.number');
        // Берем значение количества товара
        var currentValue = parseInt($input.val());
        // Если количества больше одного, то только тогда делаем -1
        if (currentValue > 0) {
            $input.val(currentValue - 1);
            // Запускаем функцию определенную ниже
            // с аргументами (id карты, новое количество, количество уменьшилось или прибавилось, url)
            updateCart(cartID, currentValue - 1, -1, url);
        }
    });



    function updateCart(cartID, quantity, change, url) {
        $.ajax({
            type: "POST",
            url: url,
            data: {
                cart_id: cartID,
                quantity: quantity,
                csrfmiddlewaretoken: $("[name=csrfmiddlewaretoken]").val(),
            },

            success: function (data) {
                var goodsInCartCount = $("#goods-in-cart-count");

                updateVariantBadge(data.variant_id, data.qty_in_cart);
                $("#goods-in-cart-count").text(data.total_qty);

                // ───── бейдж размера ────────────────────────────────
                const $badge = $(`.cart-qty-badge[data-variant-id="${data.variant_id}"]`);

                if ($badge.length) {
                    // бейдж уже есть → просто обновили число
                    $badge.text(data.qty_in_cart);
                } else if (data.qty_in_cart > 0) {
                    // бейджа нет → вставляем новый в кнопку-с-размером
                    $(`.variant-option[data-variant-id="${data.variant_id}"]`)
                        .append(
                            `<span class="cart-qty-badge ms-1" data-variant-id="${data.variant_id}">
                            ${data.qty_in_cart}
                        </span>`
                        );
                }


                $(`button.increment[data-cart-id="${data.cart_id}"]`)
                    .closest(".input-group")
                    .find("input.number")
                    .val(data.quantity);

                if (data.quantity === 0) {
                    $(`.product-cart-block[data-product-id="${data.product_id}"]`).html(data.cart_item_button_html);
                }

                $(`button.increment[data-cart-id="${data.cart_id}"]`)
                    .toggleClass("disabled", !data.can_increment);

                $("#cart-items-container").html(data.cart_items_html);


            },
            error: function (data) {
                console.log("Ошибка при добавлении товара в корзину");
            },
        });
    }

    // Берем из разметки элемент по id - оповещения от django
    var notification = $('#notification');
    // И через 7 сек. убираем
    if (notification.length > 0) {
        setTimeout(function () {
            notification.alert('close');
        }, 1000);
    }

    // При клике по значку корзины открываем всплывающее(модальное) окно
    $('#modalButton').click(function () {
        $('#exampleModal').appendTo('body');

        $('#exampleModal').modal('show');

        $(".variant-option").removeClass("active");
        $(".product-cart-block .add-to-cart").removeAttr("data-variant-id").attr("disabled", true);
    });

    // Собыите клик по кнопке закрыть окна корзины
    $('#exampleModal .btn-close').click(function () {
        $('#exampleModal').modal('hide');
    });


    // При клике по Посмотреть в AR корзины открываем всплывающее(модальное) окно
    $('#modalButtonAR').click(function () {
        $('#exampleModalAR').appendTo('body');

        $('#exampleModalAR').modal('show');

        $(".variant-option").removeClass("active");
        $(".product-cart-block .add-to-cart").removeAttr("data-variant-id").attr("disabled", true);
    });

    // Собыите клик по кнопке закрыть окна AR
    $('#exampleModalAR .btn-close').click(function () {
        $('#exampleModalAR').modal('hide');
    });

    // Обработчик события радиокнопки выбора способа доставки
    $("input[name='requires_delivery']").change(function () {
        var selectedValue = $(this).val();
        // Скрываем или отображаем input ввода адреса доставки
        if (selectedValue === "1") {
            $("#deliveryAddressField").show();
        } else {
            $("#deliveryAddressField").hide();
        }
    });


    let selectedGender = null;

    document.querySelectorAll('.gender-filter').forEach(button => {
        button.addEventListener('click', function (event) {
            event.preventDefault();
            event.stopPropagation();

            selectedGender = this.getAttribute('data-gender'); // ← сохраняем выбор

            // скрываем неподходящие подкатегории
            document.querySelectorAll('.subcategory-item').forEach(item => {
                const itemGender = item.getAttribute('data-gender');
                item.style.display = (itemGender === selectedGender || itemGender === 'U') ? 'list-item' : 'none';

                // обновляем ссылку внутри каждой подкатегории
                const url = new URL(window.location.href);
                url.searchParams.set('gender', selectedGender); // обновляем или добавляем ?gender=F

                // Обновляем адресную строку без перезагрузки
                window.history.replaceState({}, '', url);

                // Обновляем все ссылки в выпадающем меню
                document.querySelectorAll('.dropdown-menu a').forEach(link => {
                    const linkUrl = new URL(link.href);
                    linkUrl.searchParams.set('gender', selectedGender);
                    link.href = linkUrl.toString();
                });

                // Снимаем выделение со всех кнопок
                document.querySelectorAll('.gender-filter').forEach(btn => {
                    btn.classList.remove('active-gender');
                });

                // Добавляем активный класс на выбранную
                this.classList.add('active-gender');
            });
        });
    });




    // Обработчик события для увеличения значения
    $(document).on("click", ".increment", function () {
        // Берем ссылку на контроллер django из атрибута data-cart-change-url
        var url = $(this).data("cart-change-url");
        // Берем id корзины из атрибута data-cart-id
        var cartID = $(this).data("cart-id");
        // Ищем ближайшеий input с количеством 
        var $input = $(this).closest('.input-group').find('.number');
        // Берем значение количества товара
        var currentValue = parseInt($input.val());

        // 🧠 Новый блок — локальный максимум
        // const max = parseInt($(this).data("max"));
        // if (!isNaN(max) && currentValue >= max) {
        //     // Можно добавить всплывающее сообщение тут
        //     alert("Все товары этого размера уже добавлены в корзину.");
        //     return;
        // }
        updateCart(cartID, currentValue + 1, 1, url);
    });

});