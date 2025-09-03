from django.contrib import admin
from .models import UserModel, PageModel, QAModel


@admin.register(UserModel)
class UserModelAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'reference_number', 'created_at', 'last_seen')
    search_fields = ('user_id', 'reference_number')
    readonly_fields = ('created_at', 'last_seen')


@admin.register(PageModel)
class PageModelAdmin(admin.ModelAdmin):
    list_display = ('page_title',)
    search_fields = ('page_title',)


@admin.register(QAModel)
class QAModelAdmin(admin.ModelAdmin):
    list_display = ('slide_title', 'user', 'page', 'start_time', 'stop_time')
    search_fields = ('slide_title', 'user__user_id', 'page__page_title')
    list_filter = ('page', 'user')