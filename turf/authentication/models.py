from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):

    ROLE_CHOICES = [
        ('user', 'User'),
        ('owner', 'Turf Owner'),
    ]

    user = models.OneToOneField(
        User, on_delete=models.CASCADE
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

    SLOT_DURATION_CHOICES = [
        (30, '30 Minutes'),
        (60, '1 Hour'),
        (120, '2 Hours'),
    ]

    owner = models.ForeignKey(
        User, on_delete=models.CASCADE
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

    slot_duration = models.PositiveIntegerField(
        choices=SLOT_DURATION_CHOICES,
        default=60
    )

    peak_start_time = models.TimeField(
        null=True,
        blank=True
    )

    peak_end_time = models.TimeField(
        null=True,
        blank=True
    )

    peak_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True
    )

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


class TimeSlot(models.Model):

    turf = models.ForeignKey(
        Turf,
        on_delete=models.CASCADE,
        related_name='slots'
    )

    start_time = models.TimeField()
    end_time = models.TimeField()

    price = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    is_peak = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['start_time']

        constraints = [
            models.UniqueConstraint(
                fields=['turf', 'start_time'],
                name='unique_turf_slot_start'
            )
        ]

    def __str__(self):
        return f"{self.turf.name} - {self.start_time}"