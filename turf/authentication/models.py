from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):

    ROLE_CHOICES = [
        ('user', 'User'),
        ('owner', 'Turf Owner'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='user'
    )

    def __str__(self):
        return self.user.username


class Turf(models.Model):

    APPROVAL_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    name = models.CharField(max_length=100)

    location = models.CharField(max_length=200)

    sport = models.CharField(max_length=50)

    price = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    opening_time = models.TimeField()

    closing_time = models.TimeField()

    description = models.TextField(blank=True)

    approval_status = models.CharField(
        max_length=10,
        choices=APPROVAL_CHOICES,
        default='pending'
    )

    is_active = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    