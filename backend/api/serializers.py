from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password


class TextAnalysisSerializer(serializers.Serializer):
    texts = serializers.ListField(
        child=serializers.CharField(),
        min_length=2,
        max_length=10
    )
    threshold = serializers.FloatField(default=0.8, min_value=0, max_value=1)
    check_grammar = serializers.BooleanField(default=True)
    check_ai = serializers.BooleanField(default=True)


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(
        write_only=True, 
        required=True, 
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password2 = serializers.CharField(
        write_only=True, 
        required=True,
        style={'input_type': 'password'}
    )
    email = serializers.EmailField(required=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password2', 'first_name', 'last_name')
        extra_kwargs = {
            'first_name': {'required': False},
            'last_name': {'required': False}
        }
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        
        if User.objects.filter(email=attrs['email']).exists():
            raise serializers.ValidationError({"email": "Email already registered."})
        
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        return user


class UserSerializer(serializers.ModelSerializer):
    """Serializer for user details"""
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'date_joined', 'is_active')
        read_only_fields = ('id', 'date_joined', 'is_active')


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for password change"""
    old_password = serializers.CharField(required=True, style={'input_type': 'password'})
    new_password = serializers.CharField(required=True, validators=[validate_password], style={'input_type': 'password'})
    new_password2 = serializers.CharField(required=True, style={'input_type': 'password'})
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError({"new_password": "Password fields didn't match."})
        return attrs


class WebCrawlSerializer(serializers.Serializer):
    """Serializer for web crawling requests"""
    url = serializers.URLField(required=True)
    text = serializers.CharField(required=True, min_length=100)
    threshold = serializers.FloatField(default=0.7, min_value=0, max_value=1)
    stay_on_domain = serializers.BooleanField(default=True)


class URLCompareSerializer(serializers.Serializer):
    """Serializer for comparing text against URLs"""
    urls = serializers.ListField(
        child=serializers.URLField(),
        min_length=1,
        max_length=10
    )
    text = serializers.CharField(required=True, min_length=50)
    threshold = serializers.FloatField(default=0.7, min_value=0, max_value=1)


class AIDetectionSerializer(serializers.Serializer):
    """Serializer for AI detection requests"""
    text = serializers.CharField(required=True, min_length=100)
    services = serializers.ListField(
        child=serializers.ChoiceField(choices=['gptzero', 'deepseek', 'openai', 'local']),
        required=False,
        default=['local']
    )
    use_all_available = serializers.BooleanField(default=False)