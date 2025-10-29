from django.test import TestCase
from django.db import IntegrityError

from .models import Category, Ingredient


class CategoryModelTests(TestCase):
    def test_str_returns_name(self):
        cat = Category.objects.create(name="Spices")
        self.assertEqual(str(cat), "Spices")

    def test_name_max_length_constraint(self):
        # Django CharField will enforce max_length at the DB level for certain backends
        # but to be safe we ensure saving a too-long name raises a DataError/IntegrityError
        long_name = "x" * 101
        with self.assertRaises(Exception):
            # Depending on backend, could be DataError or IntegrityError. We use generic Exception.
            Category.objects.create(name=long_name)


class IngredientModelTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Vegetables")

    def test_str_returns_name(self):
        ing = Ingredient.objects.create(name="Tomato", notes="Juicy", category=self.category)
        self.assertEqual(str(ing), "Tomato")

    def test_ingredient_belongs_to_category(self):
        ing = Ingredient.objects.create(name="Cucumber", notes="Crunchy", category=self.category)
        self.assertEqual(ing.category, self.category)
        self.assertIn(ing, self.category.ingredients.all())

    def test_related_name_ingredients_on_category(self):
        Ingredient.objects.create(name="Onion", notes="Sharp", category=self.category)
        Ingredient.objects.create(name="Garlic", notes="Pungent", category=self.category)
        related = list(self.category.ingredients.order_by("name").values_list("name", flat=True))
        self.assertEqual(related, ["Garlic", "Onion"])  # alphabetical by name

    def test_cascade_delete_category_deletes_ingredients(self):
        ing = Ingredient.objects.create(name="Pepper", notes="Hot", category=self.category)
        self.category.delete()
        self.assertFalse(Ingredient.objects.filter(pk=ing.pk).exists())

    def test_notes_can_be_blank_string_in_memory_but_required_by_db(self):
        # TextField without blank=True cannot be empty at model validation level
        # Here we verify saving an empty notes string raises an IntegrityError/ValidationError
        with self.assertRaises(Exception):
            Ingredient.objects.create(name="Celery", notes="", category=self.category)
