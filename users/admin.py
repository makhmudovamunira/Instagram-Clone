from django.contrib import admin
from .models import User,UserConfirmation
# Register your models here.
class UserModelAdmin(admin.ModelAdmin):
    list_display = ('username','phone_number', 'email', 'password')

class UserModelAdminConfirmation(admin.ModelAdmin):
    list_display = ('user','expiration_time', 'code')

admin.site.register(User, UserModelAdmin)
admin.site.register(UserConfirmation, UserModelAdminConfirmation)