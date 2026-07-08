from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
# Create your models here.
class TripPurpose(models.Model):
    name = models.CharField(max_length=100, unique=True)
    def __str__(self):
        return self.name

class Application(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
    purpose = models.ForeignKey(
        TripPurpose,
        on_delete=models.PROTECT,
        related_name="applications"
    )
    description = models.TextField()
    field = models.CharField(max_length=100)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    importance = models.IntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )
    email = models.EmailField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    created_date = models.DateTimeField(auto_now_add=True)
    is_deleted = models.BooleanField(default=False)
    def __str__(self):
        return f"{self.field} ({self.start_date} - {self.end_date})"

class Comment(models.Model):
    text = models.TextField()
    created_date = models.DateTimeField(auto_now_add=True)
    parent_id = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="comment"
    )
    def __str__(self):
        return f"{self.text} ({self.created_date}) {self.parent_id}"

class StatusHistory(models.Model):
    prev = models.CharField(max_length=20)
    new = models.CharField(max_length=20)
    changed_date = models.DateTimeField(auto_now_add=True)
    parent_id = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="status_history",
    )
    def __str__(self):
        return f"{self.prev} -> {self.new} ({self.changed_date})"


