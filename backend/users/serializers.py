from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.password_validation import validate_password
from .models import CustomUser


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Agrega username, role y email dentro del payload del JWT."""
    @classmethod
    def get_token(cls, user):
        token              = super().get_token(user)
        token['username']  = user.username
        token['role']      = user.role
        token['email']     = user.email
        return token


class RegisterSerializer(serializers.ModelSerializer):
    password  = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True)  # Confirmación de contraseña

    class Meta:
        model  = CustomUser
        fields = ('username', 'email', 'password', 'password2', 'first_name', 'last_name')

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({'password': 'Las contraseñas no coinciden.'})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        return CustomUser.objects.create_user(**validated_data)


class UserProfileSerializer(serializers.ModelSerializer):
    avatar_url    = serializers.SerializerMethodField()
    stories_count = serializers.SerializerMethodField()  # Solo historias publicadas

    class Meta:
        model            = CustomUser
        fields           = ('id', 'username', 'email', 'first_name', 'last_name',
                            'role', 'bio', 'avatar', 'avatar_url', 'is_suspended',
                            'stories_count', 'created_at')
        read_only_fields = ('id', 'role', 'is_suspended', 'created_at')

    def get_avatar_url(self, obj):
        request = self.context.get('request')
        if obj.avatar and request:
            return request.build_absolute_uri(obj.avatar.url)
        return None

    def get_stories_count(self, obj):
        return obj.stories.filter(status='published').count()


class UserAdminSerializer(serializers.ModelSerializer):
    """Vista completa para el panel admin — incluye campos internos."""
    stories_count = serializers.SerializerMethodField()

    class Meta:
        model  = CustomUser
        fields = ('id', 'username', 'email', 'first_name', 'last_name',
                  'role', 'bio', 'is_suspended', 'is_active',
                  'stories_count', 'date_joined', 'created_at')

    def get_stories_count(self, obj):
        return obj.stories.count()
