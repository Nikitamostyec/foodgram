from django.contrib.auth.models import AbstractUser
from django.db import models

from constants import MAX_LENGTH, USER_MAX_LENGTH


class User(AbstractUser):
    email = models.EmailField(
        'email address',
        unique=True,
        max_length=MAX_LENGTH
    )
    first_name = models.CharField('first name', max_length=USER_MAX_LENGTH)
    last_name = models.CharField('last name', max_length=USER_MAX_LENGTH)
    avatar = models.ImageField(
        'avatar',
        upload_to='avatars/',
        blank=True,
        null=True
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    class Meta:
        verbose_name = 'user'
        verbose_name_plural = 'users'
        ordering = ['username']

    def __str__(self):
        return self.username


class Follow(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='follower'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='following'
    )

    class Meta:
        verbose_name = 'subscription'
        verbose_name_plural = 'subscriptions'
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'author'],
                name='unique_follow'
            )
        ]

    def __str__(self):
        return f'{self.user} follows {self.author}'
