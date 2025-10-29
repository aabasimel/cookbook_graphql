import graphene
from graphene_django import DjangoObjectType
from ingredients.models import Category,Ingredient 
class CategoryType(DjangoObjectType):
    class Meta:
        model=Category
        fields=("id","name","ingredients")

class IngredientsType(DjangoObjectType):
    class Meta:
        model=Ingredient
        fields=("id","name","notes","category")

class Query(graphene.ObjectType):
    all_ingredients=graphene.List(IngredientsType)
    category_by_name=graphene.Field(CategoryType,name=graphene.String(required=True))

    def resolve_all_ingredients(root,info):
        return Ingredient.objects.select_related("category").all()
    
    def resolve_category_by_name(root,info,name):
        try:
            return Category.objects.get(name=name)
        except Category.DoesNotExist:
            return None
        
class CreateIngredient(graphene.Mutation):
    ingredient = graphene.Field(IngredientsType)

    class Arguments:
        name = graphene.String(required=True)
        note = graphene.String(required=True)  # or notes if your model is notes
        category_name = graphene.String(required=True)  # pass category by name

    def mutate(self, info, name, notes, category_name):
        # Get or create the category
        category, created = Category.objects.get_or_create(name=category_name)
        
        # Create the ingredient
        ingredient = Ingredient.objects.create(name=name, notes=notes, category=category)
        
        return CreateIngredient(ingredient=ingredient)


class CreateCategory(graphene.Mutation):
    category=graphene.Field(CategoryType)

    class Arguments:
        name=graphene.String(required=True)
    def mutate(self, info, name):
        category = Category.objects.create(name=name)
        return CreateCategory(category=category)
    


class Mutation(graphene.ObjectType):
    create_ingredient = CreateIngredient.Field()
    create_category = CreateCategory.Field()
schema=graphene.Schema(query=Query,mutation=Mutation)