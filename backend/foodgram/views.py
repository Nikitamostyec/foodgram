from django.shortcuts import redirect


def short_recipe_redirect(request, pk):
    """Короткая ссылка на рецепт (для ответа api/recipes/.../get-link/)."""
    return redirect('recipes-detail', pk=pk)
