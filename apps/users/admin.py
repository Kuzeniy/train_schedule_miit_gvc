from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    # В списке показываем только основные поля и роль
    list_display = ('username', 'email', 'role', 'is_active')
    list_filter = ('role', 'is_active')
    search_fields = ('username', 'email')
    
    # При редактировании — только базовые поля + роль
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Персональная информация', {'fields': ('first_name', 'last_name', 'email')}),
        ('Роль', {'fields': ('role',)}),
        ('Статус', {'fields': ('is_active',)}),
        ('Важные даты', {'fields': ('last_login', 'date_joined')}),
    )
    
    # При создании — только логин, пароль и роль
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'role'),
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """
        Автоматически выставляем технические флаги в зависимости от роли:
        - admin  → is_staff=True, is_superuser=True  (полный доступ)
        - viewer → is_staff=True, is_superuser=False (только просмотр)
        Работает и при создании, и при редактировании.
        """
        if obj.role == User.ROLE_ADMIN:
            obj.is_staff = True
            obj.is_superuser = True
        elif obj.role == User.ROLE_VIEWER:
            obj.is_staff = True
            obj.is_superuser = False
        
        super().save_model(request, obj, form, change)