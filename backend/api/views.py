from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.db.models import Q, Count, Exists, OuterRef
from django.core.paginator import Paginator
from .models import User, Review, ReviewLike, UserFavorite
from .serializers import (
    UserRegistrationSerializer, UserSerializer, UserUpdateSerializer,
    ReviewSerializer, ReviewCreateSerializer, FavoriteSerializer, FavoriteCreateSerializer
)
from .permissions import IsAdminUser, IsOwnerOrAdmin


# ============= AUTH VIEWS =============

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({'message': 'Usuário registrado com sucesso!'}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    email = request.data.get('email')
    password = request.data.get('password')
    remember_me = request.data.get('rememberMe', False)
    
    if not email or not password:
        return Response({'message': 'Por favor, forneça e-mail e senha.'}, status=status.HTTP_400_BAD_REQUEST)
    
    user = authenticate(email=email, password=password)
    
    if user is None:
        return Response({'message': 'Credenciais inválidas.'}, status=status.HTTP_401_UNAUTHORIZED)
    
    refresh = RefreshToken.for_user(user)

    refresh['user'] = {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'role': user.role,
        'avatar_url': user.avatar_url
    }
    
    # Ajusta a duração do token baseado no rememberMe
    if remember_me:
        refresh.set_exp(lifetime=RefreshToken.lifetime * 30)  # 30 dias
    
    return Response({
        'token': str(refresh.access_token),
        'refresh': str(refresh)
    })


# ============= USER VIEWS =============

# CÓDIGO ATUALIZADO PARA: backend/api/views.py

@api_view(['GET', 'PUT']) # 1. Adicionado 'PUT'
@permission_classes([IsAuthenticated])
def get_my_profile(request):

    # 2. Lógica para GET (o que já existia)
    if request.method == 'GET':
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    # 3. Lógica para PUT (copiada da view 'update_my_profile')
    elif request.method == 'PUT':
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Perfil atualizado com sucesso!'})

        # Formata a mensagem de erro (melhoria opcional, mas boa)
        try:
            first_error_field = next(iter(serializer.errors))
            first_error_message = serializer.errors[first_error_field][0]
            message = f"{first_error_field}: {first_error_message}"
        except (StopIteration, TypeError):
            message = "Os dados enviados são inválidos."

        return Response({'message': message}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def get_user_by_id(request, user_id):
    try:
        user = User.objects.get(id=user_id)
        serializer = UserSerializer(user)
        return Response(serializer.data)
    except User.DoesNotExist:
        return Response({'message': 'Usuário não encontrado.'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_all_users(request):
    search = request.GET.get('search', '')
    page = int(request.GET.get('page', 1))
    limit = int(request.GET.get('limit', 10))
    
    users = User.objects.all()
    
    if search:
        users = users.filter(Q(name__icontains=search) | Q(email__icontains=search))
    
    users = users.order_by('-id')
    
    paginator = Paginator(users, limit)
    page_obj = paginator.get_page(page)
    
    serializer = UserSerializer(page_obj, many=True)
    
    return Response({
        'total': paginator.count,
        'totalPages': paginator.num_pages,
        'currentPage': page,
        'users': serializer.data
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_avatar(request):
    if 'avatar' not in request.FILES:
        return Response({'message': 'Nenhum ficheiro enviado.'}, status=status.HTTP_400_BAD_REQUEST)
    
    avatar_file = request.FILES['avatar']
    
    # Salva o arquivo
    import os
    from django.conf import settings
    
    filename = f"avatar-{request.user.id}-{avatar_file.name}"
    filepath = os.path.join(settings.MEDIA_ROOT, filename)
    
    with open(filepath, 'wb+') as destination:
        for chunk in avatar_file.chunks():
            destination.write(chunk)
    
    avatar_url = f"/uploads/{filename}"
    request.user.avatar_url = avatar_url
    request.user.save()
    
    return Response({
        'message': 'Avatar atualizado com sucesso!',
        'avatarUrl': avatar_url
    })


# ============= REVIEW VIEWS =============

@api_view(['GET'])
def get_reviews_by_movie(request, movie_id):
    page = int(request.GET.get('page', 1))
    limit = int(request.GET.get('limit', 10))
    
    user_id = request.user.id if request.user.is_authenticated else 0
    
    reviews = Review.objects.filter(movie_id=movie_id).select_related('user')
    
    paginator = Paginator(reviews, limit)
    page_obj = paginator.get_page(page)
    
    serializer = ReviewSerializer(page_obj, many=True, context={'request': request})
    
    return Response({
        'total': paginator.count,
        'totalPages': paginator.num_pages,
        'currentPage': page,
        'reviews': serializer.data
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_review(request):
    # Verifica se já existe review
    existing = Review.objects.filter(user=request.user, movie_id=request.data.get('movie_id')).first()
    if existing:
        return Response({'message': 'Você já avaliou este filme.'}, status=status.HTTP_409_CONFLICT)
    
    serializer = ReviewCreateSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(user=request.user)
        return Response({'message': 'Avaliação criada com sucesso!', 'reviewId': serializer.instance.id}, 
                       status=status.HTTP_201_CREATED)
    try:
        # Pega a primeira mensagem de erro do primeiro campo que falhou
        first_error_field = next(iter(serializer.errors))
        first_error_message = serializer.errors[first_error_field][0]
        # Ex: "rating: A nota deve estar entre 0.5 e 5"
        message = f"{first_error_field}: {first_error_message}"
    except (StopIteration, TypeError):
        message = "Os dados enviados são inválidos."
    
    return Response({'message': message}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_my_reviews(request):
    page = int(request.GET.get('page', 1))
    limit = int(request.GET.get('limit', 10))
    
    reviews = Review.objects.filter(user=request.user)
    
    paginator = Paginator(reviews, limit)
    page_obj = paginator.get_page(page)
    
    serializer = ReviewSerializer(page_obj, many=True, context={'request': request})
    
    return Response({
        'total': paginator.count,
        'totalPages': paginator.num_pages,
        'currentPage': page,
        'reviews': serializer.data
    })


# CÓDIGO ATUALIZADO PARA: backend/api/views.py

@api_view(['PUT', 'DELETE']) # 1. Adicionado 'DELETE'
@permission_classes([IsAuthenticated])
def update_my_review(request, review_id):
    try:
        review = Review.objects.get(id=review_id, user=request.user)
    except Review.DoesNotExist:
        return Response({'message': 'Avaliação não encontrada.'}, status=status.HTTP_404_NOT_FOUND)

    # 2. Lógica para PUT (o que já existia)
    if request.method == 'PUT':
        rating = request.data.get('rating')
        comment = request.data.get('comment')

        if not rating or not comment:
            return Response({'message': 'Nota e comentário são obrigatórios.'}, status=status.HTTP_400_BAD_REQUEST)

        review.rating = rating
        review.comment = comment
        review.save()

        return Response({'message': 'Avaliação atualizada com sucesso!'})

    # 3. Lógica para DELETE (copiada da view 'delete_my_review')
    elif request.method == 'DELETE':
        review.delete()
        return Response({'message': 'Avaliação excluída com sucesso.'})

# CÓDIGO PARA ADICIONAR DE VOLTA: backend/api/views.py

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_review_admin(request, review_id):
    if request.user.role != 'admin':
        return Response({'message': 'Acesso negado.'}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        review = Review.objects.get(id=review_id)
        review.delete()
        return Response({'message': 'Avaliação deletada com sucesso.'})
    except Review.DoesNotExist:
        return Response({'message': 'Avaliação não encontrada.'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
def get_reviews_by_user(request, user_id):
    page = int(request.GET.get('page', 1))
    limit = int(request.GET.get('limit', 10))
    
    reviews = Review.objects.filter(user_id=user_id)
    
    paginator = Paginator(reviews, limit)
    page_obj = paginator.get_page(page)
    
    serializer = ReviewSerializer(page_obj, many=True, context={'request': request})
    
    return Response({
        'total': paginator.count,
        'totalPages': paginator.num_pages,
        'currentPage': page,
        'reviews': serializer.data
    })


@api_view(['GET'])
def get_recent_reviews_by_user(request, user_id):
    reviews = Review.objects.filter(user_id=user_id).order_by('-created_at')[:7]
    serializer = ReviewSerializer(reviews, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_all_reviews_admin(request):
    if request.user.role != 'admin':
        return Response({'message': 'Acesso negado.'}, status=status.HTTP_403_FORBIDDEN)
    
    page = int(request.GET.get('page', 1))
    limit = int(request.GET.get('limit', 10))
    search = request.GET.get('search', '')
    
    reviews = Review.objects.select_related('user').all()
    
    if search:
        reviews = reviews.filter(movie_title__icontains=search)
    
    reviews = reviews.order_by('-created_at')
    
    paginator = Paginator(reviews, limit)
    page_obj = paginator.get_page(page)
    
    data = []
    for review in page_obj:
        data.append({
            'id': review.id,
            'comment': review.comment,
            'rating': float(review.rating),
            'movie_title': review.movie_title,
            'created_at': review.created_at,
            'userName': review.user.name
        })
    
    return Response({
        'total': paginator.count,
        'totalPages': paginator.num_pages,
        'currentPage': page,
        'reviews': data
    })


# ============= LIKE VIEWS =============

# CÓDIGO ATUALIZADO PARA: backend/api/views.py

@api_view(['POST', 'DELETE']) # 1. Adicionado 'DELETE'
@permission_classes([IsAuthenticated])
def like_review(request, review_id):

    # 2. Lógica para POST (o que já existia)
    if request.method == 'POST':
        try:
            review = Review.objects.get(id=review_id)
        except Review.DoesNotExist:
            return Response({'message': 'Avaliação não encontrada.'}, status=status.HTTP_404_NOT_FOUND)

        like, created = ReviewLike.objects.get_or_create(user=request.user, review=review)

        if not created:
            return Response({'message': 'Você já curtiu esta avaliação.'}, status=status.HTTP_409_CONFLICT)

        return Response({'message': 'Avaliação curtida!'}, status=status.HTTP_201_CREATED)

    # 3. Lógica para DELETE (copiada da view 'unlike_review')
    elif request.method == 'DELETE':
        try:
            like = ReviewLike.objects.get(user=request.user, review_id=review_id)
            like.delete()
            return Response({'message': 'Avaliação descurtida.'})
        except ReviewLike.DoesNotExist:
            return Response({'message': 'Você não curtiu esta avaliação.'}, status=status.HTTP_404_NOT_FOUND)

# ============= FAVORITES VIEWS =============

@api_view(['GET', 'POST']) # 1. Adicionado 'POST'
@permission_classes([IsAuthenticated])
def get_user_favorites(request):

    # 2. Lógica para GET (o que já existia)
    if request.method == 'GET':
        favorites = UserFavorite.objects.filter(user=request.user).order_by('-created_at')
        serializer = FavoriteSerializer(favorites, many=True)
        return Response(serializer.data)

    # 3. Lógica para POST (copiada da view 'add_favorite')
    if request.method == 'POST':
        serializer = FavoriteCreateSerializer(data=request.data)
        if serializer.is_valid():
            movie_id = serializer.validated_data['movie_id']

            # Verifica se já existe
            if UserFavorite.objects.filter(user=request.user, movie_id=movie_id).exists():
                return Response({'message': 'Este filme já está nos seus favoritos.'}, 
                              status=status.HTTP_409_CONFLICT)

            serializer.save(user=request.user)
            return Response({'message': 'Filme adicionado aos favoritos!'}, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_favorite_ids(request):
    favorite_ids = UserFavorite.objects.filter(user=request.user).values_list('movie_id', flat=True)
    return Response(list(favorite_ids))

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def remove_favorite(request, movie_id):
    try:
        favorite = UserFavorite.objects.get(user=request.user, movie_id=movie_id)
        favorite.delete()
        return Response({'message': 'Filme removido dos favoritos.'})
    except UserFavorite.DoesNotExist:
        return Response({'message': 'Favorito não encontrado.'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def get_favorites_by_user(request, user_id):
    favorites = UserFavorite.objects.filter(user_id=user_id).order_by('-created_at')
    serializer = FavoriteSerializer(favorites, many=True)
    return Response(serializer.data)