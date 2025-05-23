import re
from django.db import models
from django.db.models import JSONField
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse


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


class Products(models.Model):
    name = models.CharField(max_length=150, unique=True, verbose_name="Название")
    slug = models.SlugField(
        max_length=200, unique=True, blank=True, null=True, verbose_name="URL"
    )
    description = models.JSONField(blank=True, null=True, verbose_name="Описание")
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
