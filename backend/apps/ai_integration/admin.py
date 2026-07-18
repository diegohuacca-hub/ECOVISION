from django.contrib import admin
from .models import ChatHistory, Recommendation

admin.site.register([ChatHistory, Recommendation])
