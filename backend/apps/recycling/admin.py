from django.contrib import admin
from .models import Material, EnvironmentalFactor, RecyclingRecord, EnvironmentalStatistics

admin.site.register([Material, EnvironmentalFactor, RecyclingRecord, EnvironmentalStatistics])
