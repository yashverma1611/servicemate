from django.contrib import admin
from .models import Category, Service, ProviderProfile

@admin.register(ProviderProfile)
class ProviderProfileAdmin(admin.ModelAdmin):
    list_display = ('business_name', 'get_email', 'experience_years', 'is_approved', 'average_rating')
    list_filter = ('is_approved', 'experience_years')
    search_fields = ('business_name', 'user__username', 'user__email')
    actions = ['approve_providers', 'revoke_approval']

    def get_email(self, obj):
        return obj.user.email
    get_email.short_description = 'User Email'

    @admin.action(description="Approve selected service providers")
    def approve_providers(self, request, queryset):
        queryset.update(is_approved=True)
        self.message_user(request, "Selected providers have been approved and activated.")

    @admin.action(description="Revoke approval for selected providers")
    def revoke_approval(self, request, queryset):
        queryset.update(is_approved=False)
        self.message_user(request, "Selected providers have been suspended.")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'icon_class', 'is_active')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'provider', 'price', 'duration_minutes', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('title', 'provider__business_name')
