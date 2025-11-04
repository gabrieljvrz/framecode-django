from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('auth/register', views.register, name='register'),
    path('auth/login', views.login, name='login'),
    
    # Users
    path('users/me', views.get_my_profile, name='get_my_profile'),
    path('users/me', views.update_my_profile, name='update_my_profile'),
    path('users/me/avatar', views.upload_avatar, name='upload_avatar'),
    path('users/', views.get_all_users, name='get_all_users'),
    path('users/<int:user_id>', views.get_user_by_id, name='get_user_by_id'),
    
    # Reviews
    path('reviews/<str:movie_id>', views.get_reviews_by_movie, name='get_reviews_by_movie'),
    path('reviews/', views.create_review, name='create_review'),
    path('reviews/user/me', views.get_my_reviews, name='get_my_reviews'),
    path('reviews/me/<int:review_id>', views.update_my_review, name='update_my_review'),
    path('reviews/me/<int:review_id>', views.delete_my_review, name='delete_my_review'),
    path('reviews/<int:review_id>', views.delete_review_admin, name='delete_review_admin'),
    path('reviews/all/reviews', views.get_all_reviews_admin, name='get_all_reviews_admin'),
    path('reviews/user/<int:user_id>', views.get_reviews_by_user, name='get_reviews_by_user'),
    path('reviews/user/<int:user_id>/recent', views.get_recent_reviews_by_user, name='get_recent_reviews_by_user'),
    
    # Likes
    path('reviews/<int:review_id>/like', views.like_review, name='like_review'),
    path('reviews/<int:review_id>/like', views.unlike_review, name='unlike_review'),
    
    # Favorites
    path('favorites/', views.get_user_favorites, name='get_user_favorites'),
    path('favorites/ids', views.get_user_favorite_ids, name='get_user_favorite_ids'),
    path('favorites/', views.add_favorite, name='add_favorite'),
    path('favorites/<str:movie_id>', views.remove_favorite, name='remove_favorite'),
    path('favorites/user/<int:user_id>', views.get_favorites_by_user, name='get_favorites_by_user'),
]