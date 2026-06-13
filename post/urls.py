from .views import PostListAPIView, PostCreateAPIView, PostRetrieveUpdateDestroyView, PostCommentListView, \
    PostCommentCreateAPIView, CommentListCreateAPIView, PostLikeListView,CommentRetrieveView,CommentLikeListView,\
PostLikeApiView,CommentLikeApiView
from django.urls import path
urlpatterns = [
    path('list/', PostListAPIView.as_view(), name='post-list'),
    path('create/', PostCreateAPIView.as_view(), name='post-create'),
    path('<uuid:pk>/', PostRetrieveUpdateDestroyView.as_view(), name='post-retrieve'),
    path('<uuid:pk>/comments/', PostCommentListView.as_view(), name='post-comments'),
    path('<uuid:pk>/comments/create/', PostCommentCreateAPIView.as_view(), name='post-comment-create'),
    path('comments/', CommentListCreateAPIView.as_view(), name='comment-create'),
    path('<uuid:pk>/likes/', PostLikeListView.as_view(), name='post-likes'),
    path('comments/<uuid:pk>/', CommentRetrieveView.as_view(), name='comment-retrieve'),
    path('comments/<uuid:pk>/likes/', CommentLikeListView.as_view(), name='comment-retrieve'),

    path('<uuid:pk>/create-delete-like/', PostLikeApiView.as_view(), name='post-create-delete-like'),
    path('comment/<uuid:pk>/create-delete-like/', CommentLikeApiView.as_view(), name='comment-create-delete-like'),

]