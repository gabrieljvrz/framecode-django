from rest_framework import serializers
from .models import User, Review, ReviewLike, UserFavorite
from django.contrib.auth.password_validation import validate_password

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    
    class Meta:
        model = User
        fields = ('name', 'email', 'cpf', 'data_nascimento', 'password')
    
    def create(self, validated_data):
        user = User.objects.create_user(
            email=validated_data['email'],
            name=validated_data['name'],
            cpf=validated_data['cpf'],
            data_nascimento=validated_data['data_nascimento'],
            password=validated_data['password']
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'name', 'email', 'role', 'avatar_url', 'created_at')
        read_only_fields = ('id', 'created_at')


class UserUpdateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, allow_blank=True)
    
    class Meta:
        model = User
        fields = ('name', 'email', 'password')
    
    def update(self, instance, validated_data):
        instance.name = validated_data.get('name', instance.name)
        instance.email = validated_data.get('email', instance.email)
        
        password = validated_data.get('password')
        if password:
            instance.set_password(password)
        
        instance.save()
        return instance


class ReviewSerializer(serializers.ModelSerializer):
    userName = serializers.CharField(source='user.name', read_only=True)
    avatar_url = serializers.CharField(source='user.avatar_url', read_only=True)
    like_count = serializers.SerializerMethodField()
    user_has_liked = serializers.SerializerMethodField()
    
    class Meta:
        model = Review
        fields = ('id', 'user_id', 'movie_id', 'movie_title', 'rating', 'comment', 
                  'created_at', 'userName', 'avatar_url', 'like_count', 'user_has_liked')
        read_only_fields = ('id', 'user_id', 'created_at')
    
    def get_like_count(self, obj):
        return obj.likes.count()
    
    def get_user_has_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False


class ReviewCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ('rating', 'comment', 'movie_id', 'movie_title')
    
    def validate_rating(self, value):
        if value < 0.5 or value > 5:
            raise serializers.ValidationError("A nota deve estar entre 0.5 e 5")
        return value


class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserFavorite
        fields = ('movie_id', 'movie_title', 'movie_poster_path', 'created_at')
        read_only_fields = ('created_at',)


class FavoriteCreateSerializer(serializers.ModelSerializer):
    movieId = serializers.CharField(source='movie_id', write_only=True)
    movieTitle = serializers.CharField(source='movie_title', write_only=True)
    moviePosterPath = serializers.CharField(source='movie_poster_path', write_only=True, required=False)
    
    class Meta:
        model = UserFavorite
        fields = ('movieId', 'movieTitle', 'moviePosterPath')