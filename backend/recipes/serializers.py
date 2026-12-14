from drf_extra_fields.fields import Base64ImageField
from rest_framework import serializers

from foodgram.utils import get_file_url
from users.serializers import UserSerializer

from .minified import RecipeMinifiedSerializer
from .models import (
    Favorite,
    Ingredient,
    Recipe,
    RecipeIngredient,
    ShoppingCart,
    Tag,
)


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ('id', 'name', 'slug')


class IngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingredient
        fields = ('id', 'name', 'measurement_unit')


class IngredientInRecipeSerializer(serializers.ModelSerializer):
    """Ингредиент внутри рецепта вместе с количеством."""

    id = serializers.IntegerField(source='ingredient.id', read_only=True)
    name = serializers.CharField(source='ingredient.name', read_only=True)
    measurement_unit = serializers.CharField(
        source='ingredient.measurement_unit',
        read_only=True,
    )

    class Meta:
        model = RecipeIngredient
        fields = ('id', 'name', 'measurement_unit', 'amount')
        read_only_fields = fields


class RecipeIngredientWriteSerializer(serializers.ModelSerializer):
    """Входной формат ингредиента при создании рецепта."""

    id = serializers.PrimaryKeyRelatedField(
        queryset=Ingredient.objects.all(),
        source='ingredient',
    )

    class Meta:
        model = RecipeIngredient
        fields = ('id', 'amount')


class RecipeSerializer(RecipeMinifiedSerializer):
    """Полное представление рецепта."""

    tags = TagSerializer(many=True, read_only=True)
    author = UserSerializer(read_only=True)
    ingredients = IngredientInRecipeSerializer(
        source='recipe_ingredients',
        many=True,
        read_only=True,
    )
    is_favorited = serializers.SerializerMethodField()
    is_in_shopping_cart = serializers.SerializerMethodField()

    class Meta(RecipeMinifiedSerializer.Meta):
        fields = (
            'id',
            'tags',
            'author',
            'ingredients',
            'is_favorited',
            'is_in_shopping_cart',
            'name',
            'image',
            'text',
            'cooking_time',
        )
        read_only_fields = fields

    def get_is_favorited(self, obj):
        request = self.context.get('request')
        return bool(
            request
            and request.user.is_authenticated
            and obj.favorites.filter(user=request.user).exists()
        )

    def get_is_in_shopping_cart(self, obj):
        request = self.context.get('request')
        return bool(
            request
            and request.user.is_authenticated
            and obj.shopping_cart.filter(user=request.user).exists()
        )


class UserRecipeSerializer(serializers.ModelSerializer):
    """Общая логика избранного и списка покупок."""

    error_message = 'Рецепт уже добавлен.'

    class Meta:
        fields = ('user', 'recipe')

    def validate(self, attrs):
        manager = self.Meta.model.objects
        if manager.filter(
            user=attrs['user'],
            recipe=attrs['recipe'],
        ).exists():
            raise serializers.ValidationError(self.error_message)
        return attrs

    def to_representation(self, instance):
        return RecipeMinifiedSerializer(
            instance.recipe,
            context=self.context,
        ).data


class FavoriteSerializer(UserRecipeSerializer):
    error_message = 'Рецепт уже добавлен в избранное.'

    class Meta(UserRecipeSerializer.Meta):
        model = Favorite


class ShoppingCartSerializer(UserRecipeSerializer):
    error_message = 'Рецепт уже добавлен в список покупок.'

    class Meta(UserRecipeSerializer.Meta):
        model = ShoppingCart


class RecipeWriteSerializer(serializers.ModelSerializer):
    """Создание и редактирование рецепта."""

    ingredients = RecipeIngredientWriteSerializer(
        many=True,
        allow_empty=False,
    )
    tags = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(),
        many=True,
        allow_empty=False,
    )
    image = Base64ImageField(required=False)

    class Meta:
        model = Recipe
        fields = (
            'ingredients',
            'tags',
            'image',
            'name',
            'text',
            'cooking_time',
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['image'].required = self.instance is None

    def validate_image(self, value):
        if not value:
            raise serializers.ValidationError('Обязательное поле.')
        return value

    def validate(self, attrs):
        if 'image' in attrs and attrs['image'] is None:
            raise serializers.ValidationError(
                {'image': 'Обязательное поле.'}
            )
        ingredients = attrs.get('ingredients')
        if ingredients is not None:
            ids = [item['ingredient'].id for item in ingredients]
            if len(ids) != len(set(ids)):
                raise serializers.ValidationError(
                    {'ingredients': 'Ингредиенты не должны повторяться.'}
                )
        tags = attrs.get('tags')
        if tags is not None:
            ids = [tag.id for tag in tags]
            if len(ids) != len(set(ids)):
                raise serializers.ValidationError(
                    {'tags': 'Теги не должны повторяться.'}
                )
        return attrs

    @staticmethod
    def _create_ingredients(recipe, ingredients):
        RecipeIngredient.objects.bulk_create(
            [
                RecipeIngredient(
                    recipe=recipe,
                    ingredient=item['ingredient'],
                    amount=item['amount'],
                )
                for item in ingredients
            ]
        )

    def create(self, validated_data):
        tags = validated_data.pop('tags')
        ingredients = validated_data.pop('ingredients')
        author = self.context['request'].user
        recipe = Recipe.objects.create(author=author, **validated_data)
        recipe.tags.set(tags)
        self._create_ingredients(recipe, ingredients)
        return recipe

    def update(self, instance, validated_data):
        tags = validated_data.pop('tags')
        ingredients = validated_data.pop('ingredients')

        instance = super().update(instance, validated_data)
        instance.tags.set(tags)
        instance.recipe_ingredients.all().delete()
        self._create_ingredients(instance, ingredients)
        return instance

    def to_representation(self, instance):
        return RecipeSerializer(instance, context=self.context).data


class RecipeImageSerializer(serializers.ModelSerializer):
    image = Base64ImageField(required=True)

    class Meta:
        model = Recipe
        fields = ('image',)


def recipe_image_url(obj, request):
    return get_file_url(obj, 'image', request)
