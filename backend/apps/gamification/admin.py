from django.contrib import admin
from .models import Pet, PetItem, Inventory, Level, Achievement, UserAchievement, Challenge, UserChallenge, Campaign, UserStats

admin.site.register([Pet, PetItem, Inventory, Level, Achievement, UserAchievement, Challenge, UserChallenge, Campaign, UserStats])
