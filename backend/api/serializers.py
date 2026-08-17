from rest_framework import serializers
from .models import User, ScreeningHistory

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'role', 'first_name', 'last_name', 'phone', 'date_of_birth', 'created_at']
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

class ScreeningHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ScreeningHistory
        fields = '__all__'