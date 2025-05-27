from django.db import models
from django.db.models import JSONField
from django.core.validators import MinValueValidator, MaxValueValidator
from django.forms import ValidationError
from django.urls import reverse

from django.utils.text import slugify


class Categories(models.Model):
    name = models.CharField(max_length=150, unique=True, verbose_name="Название")
    slug = models.SlugField(
        max_length=200, unique=True, blank=True, null=True, verbose_name="URL"
    )

    class Meta:
        db_table = "category"
        verbose_name = "Категорию"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.name
    

class Gender(models.TextChoices):
    MALE = 'M', 'Мужской'
    FEMALE = 'F', 'Женский'
    UNISEX = 'U', 'Унисекс'

    class Meta:
        db_table = "gender"
        verbose_name = "Пол"

    def __str__(self):
        return self.name


class SubCategory(models.Model):
    name = models.CharField(max_length=150, unique=True, verbose_name="Название")
    slug = models.SlugField( max_length=200, unique=True, blank=True, null=True, verbose_name="URL")
    category = models.ForeignKey(to=Categories, on_delete=models.CASCADE, verbose_name='Категория')
    gender = models.CharField(
        max_length=1,
        choices=Gender.choices,
        default=Gender.UNISEX,
        verbose_name="Пол",
    )

    class Meta:
        db_table = "subcategory"
        verbose_name = "Подкатегорию"
        verbose_name_plural = "Подкатегории"

    def __str__(self):
        return self.name

class Size(models.Model):
    category = models.ForeignKey('Categories', on_delete=models.PROTECT)
    name      = models.CharField(max_length=10)
    order     = models.PositiveSmallIntegerField(default=0)

    class Meta:
        unique_together = ('category', 'name')
        ordering        = ('category', 'order')

    def __str__(self):
        return self.name

class Products(models.Model):
    name = models.CharField(max_length=150, unique=True, verbose_name="Название")
    slug = models.SlugField(
        max_length=200, unique=True, blank=True, null=True, verbose_name="URL"
    )
    description = models.CharField(max_length=1000, blank=True, null=True, verbose_name="Описание")
    composition = models.CharField( max_length=100, blank=True, null=True, verbose_name="Состав")
    COLOR_CHOICES = [
        ('black',  'Чёрный'),
        ('grey',   'Серый'),
        ('white',  'Белый'),
        ('beige',  'Бежевый'),
        ('red',    'Красный'),
        ('pink',   'Розовый'),
        ('orange', 'Оранжевый'),
        ('yellow', 'Жёлтый'),
        ('green',  'Зелёный'),
        ('olive',  'Оливковый'),
        ('blue',   'Голубой'),
        ('aqua',   'Бирюзовый'),
        ('navy',   'Темно-синий'),
        ('brown',  'Коричневый'),
        ('purple', 'Фиолетовый'),
        ('gold',   'Золотой'),
        ('silver', 'Серебряный'),
        ('other',  'Другой'),
        # …
    ]
    color = models.CharField(
        max_length=20,
        choices=COLOR_CHOICES,
        default='other',
        verbose_name='Цвет'
    )
    link = models.URLField(blank=True, null=True, verbose_name="Ссылка")

    sizes = models.ManyToManyField(
        Size,
        through='Variant',
        related_name='products'
    )

    image = models.ImageField(
        upload_to="goods_images", blank=True, null=True, verbose_name="Изображение"
    )
    price = models.IntegerField(
        default=0, verbose_name="Цена", validators=[MinValueValidator(0), MaxValueValidator(100000)]
    )
    discount = models.IntegerField(
        default=0, verbose_name="Цена со скидкой", blank=True, null=True, validators=[MinValueValidator(0), MaxValueValidator(100000)]
    )
    quantity = models.PositiveIntegerField(default=0, verbose_name="Количество")
    category = models.ForeignKey(
        to=Categories, on_delete=models.PROTECT, verbose_name="Категория"
    )
    subcategory = models.ForeignKey(SubCategory, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Подкатегория")
    gender = models.CharField(max_length=1, choices=Gender.choices, default=Gender.UNISEX, verbose_name="Пол")

    
    def validate_model3d_extension(file):
        if not file.name.lower().endswith(('.glb', '.gltf')):
            raise ValidationError("Разрешены только файлы .glb и .gltf")
    
    model3d = models.FileField(
        upload_to="models_3d", blank=True, null=True, verbose_name="Модель 3D"
    )
    
    model_position = models.JSONField(
        blank=True, null=True,
        help_text='{"x": 0, "y": -10, "z": -70}'
    )
    model_rotation = models.JSONField(
        blank=True, null=True,
        help_text='{"x": -0.1, "y": 45, "z": 0}'
    )
    model_scale_ratio = models.SmallIntegerField(
        blank=True, null=True,
        help_text='50'
    )

    class Meta:
        db_table = "product"
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"
        ordering = ("id", )

    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse("catalog:product", kwargs={"product_slug": self.slug})
    
    
    def display_id(self):
        return f'{self.id:05}'

    
    def calculate_discount(self):
        if self.discount:
            return f'{99 - (self.discount * 100 // self.price)}'
        
        return self.price
    
    def sell_price(self):
        if self.discount and self.discount != self.price:
            return self.discount
        
        return self.price



    
class Variant(models.Model):
    """
    Конкретное предложение: кофточка #123 размера S, 10 шт на складе.
    """
    product  = models.ForeignKey(Products, on_delete=models.CASCADE)
    size     = models.ForeignKey(Size,     on_delete=models.PROTECT)
    sku      = models.CharField(max_length=50, blank=True)          # артикул
    price    = models.PositiveSmallIntegerField(default=0, blank=True, null=True)
    quantity = models.PositiveIntegerField(default=0, verbose_name='Остаток')

    def save(self, *args, **kwargs):
        if not self.sku:
            base = f"{slugify(self.product.name)[:10].upper()}-{slugify(self.size.name).replace('-', '').upper()}"
            sku  = base
            i = 1
            while Variant.objects.filter(sku=sku).exists():
                i += 1
                sku = f"{base}-{i}"
            self.sku = sku
        super().save(*args, **kwargs)

    class Meta:
        unique_together = ('product', 'size')       # один размер – один вариант
        ordering        = ('product', 'size')

    def clean(self):
        # проверяем, что размер относится к той же категории, что и товар
        if self.size.category_id != self.product.category_id:
            from django.core.exceptions import ValidationError
            raise ValidationError('Размер не соответствует категории товара.')

    def __str__(self):
        return f'{self.product} – {self.size}'