from django.contrib import admin

from ..core.models import SaveModelWithUserMixin
from . import models


@admin.register(models.Translation)
class TranslationAdmin(SaveModelWithUserMixin, admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = [
        'native',
        'foreign',
    ]
    exclude = ('user',)
