from django.contrib import admin
from .models import User, Career, Classroom, FaceEmbedding

admin.site.register([User, Career, Classroom, FaceEmbedding])
