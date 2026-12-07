from rest_framework import serializers
from django.contrib.auth.models import User

class AdminSerilizer(serializers.Serializer):

    username=serializers.CharField()
    email=serializers.CharField()
    password=serializers.CharField()

    def create(self, validated_data):
        return User.objects.create_superuser(**validated_data)


class UserSerializer(AdminSerilizer):

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)    