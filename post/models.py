from django.db import models
from django.contrib.auth import get_user_model
from django.db.models import UniqueConstraint

from shared.models import BaseModel
from django.core.validators import FileExtensionValidator, MaxLengthValidator


User = get_user_model()
class Post(BaseModel):
    author = models.ForeignKey(User, on_delete = models.CASCADE, related_name='posts')
    image = models.ImageField(upload_to = 'post_images/', validators=[
        FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png']),
    ])
    caption = models.TextField(validators=[MaxLengthValidator(2000)])

    class Meta:
        db_table  = 'posts'
        verbose_name = 'post'
        verbose_name_plural = 'posts'

    def __str__(self):
        return f"{self.author} post  {self.caption}"


class PostComment(BaseModel):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    comment = models.TextField()
    parent = models.ForeignKey('self', on_delete=models.CASCADE, related_name='child', null=True, blank=True)

    def __str__(self):
        return f" comment by {self.author.username} "

class PostLike(BaseModel):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')
    author = models.ForeignKey(User, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            UniqueConstraint(fields=['author', 'post'], name='post_like_uniq'),
        ]

class CommentLike(BaseModel):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    comment = models.ForeignKey(PostComment, on_delete=models.CASCADE, related_name='likes')
    class Meta:
        constraints = [
            UniqueConstraint(fields=['author', 'comment'], name='comment_like_uniq'),
        ]