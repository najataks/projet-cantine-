from django.contrib import admin

# Register your models here.
# parents/admin.py
# parents/admin.py
from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Parent

# Inline to add Parent info directly when creating a User
class ParentInline(admin.StackedInline):
    model = Parent
    can_delete = False
    verbose_name_plural = "Profil Parent"
    filter_horizontal = ('enfants',)  # Nice multi-select for children

class UserAdmin(BaseUserAdmin):
    inlines = (ParentInline,)

# Replace the default User admin with our improved one
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

# Optional: also register Parent separately
@admin.register(Parent)
class ParentAdmin(admin.ModelAdmin):
    list_display = ('prenom', 'nom', 'email', 'telephone')
    search_fields = ('prenom', 'nom', 'email')
    filter_horizontal = ('enfants',)