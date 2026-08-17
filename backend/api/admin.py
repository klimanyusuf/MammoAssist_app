from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, ScreeningHistory

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_active', 'created_at')
    list_filter = ('role', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('role', 'phone', 'date_of_birth')}),
    )

@admin.register(ScreeningHistory)
class ScreeningHistoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'ai_finding', 'ai_confidence', 'final_result', 'created_at')
    list_filter = ('final_result', 'created_at')