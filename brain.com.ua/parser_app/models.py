from django.db import models
from django.contrib.postgres.fields import ArrayField

class Product(models.Model):
    title = models.CharField(max_length=500, blank=True, null=True)
    colors = ArrayField(models.URLField(), blank=True, null=True)
    memory = ArrayField(models.URLField(), blank=True, null=True)
    manufacturer = models.CharField(max_length=250, blank=True, null=True)
    price_original = models.CharField(max_length=50, null=True, blank=True)
    price_discounted = models.CharField(max_length=50, null=True, blank=True)
    product_code = models.CharField(max_length=100, blank=True, null=True)
    reviews = models.CharField(blank=True, null=True)
    screen_diagonal = models.CharField(max_length=20, blank=True, null=True)
    screen_resolution = models.CharField(max_length=50, blank=True, null=True)
    img_urls = ArrayField(models.URLField(), blank=True, null=True)
    product_specs = models.JSONField(blank=True, null=True)

    def __str__(self):
        return self.title or "Unnamed Product"

    class Meta:
        db_table = 'product'
        verbose_name = 'product'
        verbose_name_plural = 'products'