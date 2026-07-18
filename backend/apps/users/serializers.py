from rest_framework import serializers
from .models import User, Career, Classroom


class RegisterSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ("id", "first_name", "last_name", "email", "password", "carrera", "salon")

    def validate(self, data):
        salon = data.get("salon")
        carrera = data.get("carrera")
        if salon and salon.carrera_id != getattr(carrera, "id", None):
            raise serializers.ValidationError({"salon": "El salón no pertenece a la carrera seleccionada."})
        return data

    def create(self, validated):
        password = validated.pop("password")
        validated["username"] = validated["email"]
        user = User(**validated)
        user.set_password(password)
        user.save()
        return user


class ProfileSerializer(serializers.ModelSerializer):
    career = serializers.CharField(source="carrera.nombre", default=None)
    level = serializers.IntegerField(source="stats.nivel", default=1)
    xp = serializers.IntegerField(source="stats.xp", default=0)

    class Meta:
        model = User
        fields = ("id", "first_name", "last_name", "email", "foto", "rol", "career", "level", "xp", "tutorial_visto")
        read_only_fields = ("id", "email", "rol", "career", "level", "xp")
