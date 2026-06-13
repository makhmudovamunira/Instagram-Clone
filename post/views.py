from tokenize import Comment

from rest_framework.response import Response
from rest_framework import status
from .models import Post, PostComment ,PostLike, CommentLike
from .serializers import PostSerializer, PostLikeSerializer, CommentLikeSerializer, CommentSerializer
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework import generics
from shared.custom_pagination import CustomPagination
from rest_framework.generics import RetrieveUpdateDestroyAPIView
from rest_framework.views import APIView

class PostListAPIView(generics.ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [AllowAny]
    pagination_class = CustomPagination

    def get_queryset(self):
        queryset = Post.objects.all()
        print(queryset)
        return queryset

class PostCreateAPIView(generics.CreateAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated, ]

    def perform_create(self, serializer):
        print(12)
        serializer.save(author=self.request.user)
        print(13)

class PostRetrieveUpdateDestroyView(RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, ]

    def put(self, request, *args, **kwargs):
        post = self.get_object()
        serializer = self.serializer_class(post, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
        {
            "success":True,
            "code": status.HTTP_200_OK,
            "message":"Post successfully updated",
            "data":serializer.data
        })
    def delete(self, request, *args, **kwargs):
        post = self.get_object()
        post.delete()
        return Response(
            {
                "success": True,
                "code": status.HTTP_204_NO_CONTENT,
                "message": "Post successfully deleted   ",
            })

class PostCommentListView(generics.ListAPIView):
    permission_classes = [AllowAny, ]
    serializer_class = CommentSerializer
    def get_queryset(self):
        post_id = self.kwargs['pk']
        queryset = PostComment.objects.filter(post__id=post_id)
        return queryset

class PostCommentCreateAPIView(generics.CreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated, ]
    def perform_create(self, serializer):
        post_id = self.kwargs['pk']
        serializer.save(author=self.request.user, post_id=post_id)

class CommentListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, ]
    queryset = PostComment.objects.all()
    pagination_class = CustomPagination
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class PostLikeListView(generics.ListAPIView):
    serializer_class = PostLikeSerializer
    permission_classes = [AllowAny, ]
    def get_queryset(self):
        post_id = self.kwargs['pk']
        queryset = PostLike.objects.filter(post__id=post_id)
        return queryset

class CommentRetrieveView(generics.RetrieveAPIView):
    queryset = PostComment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [AllowAny, ]

class CommentLikeListView(generics.ListAPIView):
    serializer_class = CommentLikeSerializer
    permission_classes = [AllowAny, ]

    def get_queryset(self):
        comment_id = self.kwargs['pk']
        queryset = CommentLike.objects.filter(comment_id=comment_id)
        return queryset

class PostLikeApiView(APIView):

    def post(self, request,pk, *args, **kwargs):
        try:
            post_like = PostLike.objects.get(
                author= self.request.user,
                post_id = pk
            )
            post_like.delete()
            serializer = PostLikeSerializer(post_like)
            data= {
                "success": True,
                "message": "Post successfully deleted",
                "code": status.HTTP_204_NO_CONTENT,
                "data": serializer.data
            }
            return Response(data)
        except PostLike.DoesNotExist:
            post_like = PostLike.objects.create(
                author=self.request.user,
                post_id = pk
            )
            serializer = PostLikeSerializer(post_like)
            data = {
                "success": True,
                "message": "Comment like done",
                "code": status.HTTP_200_OK,
                "data": serializer.data
            }
            return Response(data, status=status.HTTP_201_CREATED)
    # def delete(self, request, pk, *args, **kwargs):
    #     try:
    #         post_like = PostLike.objects.get(
    #             author=self.request.user,
    #             post_id=pk
    #         )
    #         post_like.delete()
    #         data = {
    #             "success": True,
    #             "message": "Postga like muvaffaqiyatli o'chirildi",
    #             "data": None
    #         }
    #         return Response(data, status=status.HTTP_204_NO_CONTENT)
    #     except Exception as e:
    #         data = {
    #             "success": True,
    #             "message": f"{str(e)}",
    #             "data": None
    #         }
    #         return Response(data, status=status.HTTP_400_BAD_REQUEST)

class CommentLikeApiView(APIView):
    def post(self, request, pk, *args, **kwargs):
        try:

            comment_like = CommentLike.objects.get(
                author=self.request.user,
                comment_id=pk
            )
            comment_like.delete()
            data = {
                "success": True,
                "message": "Comment like deleted"
            }
            return Response(data, status=status.HTTP_204_NO_CONTENT)
        except CommentLike.DoesNotExist:
            comment_like = CommentLike.objects.create(
                author=self.request.user,
                comment_id=pk
            )
            serializer = CommentLikeSerializer(comment_like)
            data = {
                "success": True,
                "message": "Muvaffaqiyatli like qo'shildi",
                "data": serializer.data
            }
            return Response(data, status=status.HTTP_201_CREATED)



