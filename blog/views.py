from django.utils import timezone
from django.shortcuts import get_object_or_404, render, redirect
from .forms import CommentForm, ApplicationForm, StatusForm
from .models import (
    Application,
    TripPurpose,
    Comment,
    StatusHistory
)
from django.http import HttpResponse
from django.utils import timezone
from rest_framework.response import Response
from django.db.models import Q, Count
from rest_framework.decorators import api_view
from rest_framework import status

# Create your views here.
from rest_framework import serializers
class AppSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = "__all__"

    def validate_start_date(self, value):
        if value < timezone.now():
            raise serializers.ValidationError("Start date cannot be in the past.")
        return value

    def validate(self, data):
        start = data.get("start_date")
        end = data.get("end_date")

        if start and end and end <= start:
            raise serializers.ValidationError({
                "end_date": "End date must be after start date."
            })
        return data
from .models import Comment

class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = "__all__"
        read_only_fields = ["created_date", "parent_id"]
from .models import StatusHistory

class StatusHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = StatusHistory
        fields = "__all__"
        read_only_fields = ["changed_date", "parent_id"]


def index(request):
    total = Application.objects.count()
    pending = Application.objects.filter(status="PENDING").count()
    approved = Application.objects.filter(status="APPROVED").count()
    rejected = Application.objects.filter(status="REJECTED").count()
    return render(request, "index.html", {
        "total": total,
        "pending": pending,
        "approved": approved,
        "rejected": rejected,
    })
def get_all(request):
    apps = Application.objects.all()
    status = request.GET.get("status")
    q = request.GET.get("q")
    if status:
        apps = apps.filter(status=status)
    if q:
        apps = apps.filter(
            Q(purpose__name__icontains=q) |
            Q(field__icontains=q) |
            Q(description__icontains=q) |
            Q(email__icontains=q)
        )
    return render(request, "trip_list.html", {"applications": apps})

def get_app(request, pk):
    app = get_object_or_404(Application, id=pk)
    comments = Comment.objects.filter(parent_id=app)
    status_history = StatusHistory.objects.filter(parent_id=app)
    form = CommentForm()
    return render(request, "trip_detail.html", {
        "app": app,
        "comments": comments,
        "status_history": status_history,
        "form": form,
    })

def add_app(request):
    if request.method == "POST":
        form = ApplicationForm(request.POST)
        if form.is_valid():
            app = form.save()
            return redirect("trip_detail", pk=app.pk)
    else:
        form = ApplicationForm()

    return render(request, "trip_form.html", {
        "form": form,
    })
def update_app(request, pk):
    app = get_object_or_404(Application, pk=pk)
    if request.method == "POST":
        form = ApplicationForm(request.POST, instance=app)
        if form.is_valid():
            form.save()
            return redirect("trip_detail", pk=app.pk)
    else:
        form = ApplicationForm(instance=app)

    return render(request, "trip_form.html", {
        "form": form,
        "app": app,
    })
def delete_app_view(request, pk):
    app = get_object_or_404(Application, pk=pk)
    if request.method == "POST":
        app.delete()
        return redirect("trip_list")
    return render(request, "trip_confirm_delete.html", {
        "app": app
    })
def change_status_view(request, pk):
    app = get_object_or_404(Application, pk=pk)
    old_status = app.status
    if request.method == "POST":
        form = StatusForm(request.POST, instance=app)
        if form.is_valid():
            new_app = form.save()
            StatusHistory.objects.create(
                parent_id=new_app,
                prev=old_status,
                new=new_app.status
            )
        return redirect("trip_detail", pk=app.pk)
    else:
        form = StatusForm(instance=app)
    return render(request, "trip_status_form.html", {"form": form, "app": app})
def add_comment(request, pk):
    app = get_object_or_404(Application, pk=pk)
    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.parent_id = app
            comment.save()
            return redirect("trip_detail", pk=app.pk)
    else:
        form = CommentForm()

    return render(request, "comment_form.html", {
        "form": form,
        "app": app
    })

def purpose_list(request):
    purposes = TripPurpose.objects.all()
    data = []
    for p in purposes:
        data.append({"id": p.id, "name": p.name, "count": p.applications.count()})
    return render(request, "purpose_list.html", {"data": data})
def purpose_detail(request, pk):
    purpose = get_object_or_404(TripPurpose, pk=pk)
    apps = Application.objects.filter(purpose_id=purpose)
    return render(request, "purpose_detail.html", {"purpose": purpose, "applications": apps})
def custom_404(request, exception):
    return render(request, "404.html", status=404)



def seed_data(request):
    # очищення (щоб не дублювалося)
    StatusHistory.objects.all().delete()
    Comment.objects.all().delete()
    Application.objects.all().delete()
    TripPurpose.objects.all().delete()

    # 3 цілі поїздки
    p1 = TripPurpose.objects.create(name="Conference")
    p2 = TripPurpose.objects.create(name="Client meeting")
    p3 = TripPurpose.objects.create(name="Training")

    purposes = [p1, p2, p3]

    statuses = ["PENDING", "APPROVED", "REJECTED"]
    urgencies = [1, 2, 3]

    apps = []

    # 5 заявок
    for i in range(5):
        app = Application.objects.create(
            purpose=purposes[i % 3],
            description=f"Test trip {i+1}",
            field=f"Direction {i+1}",
            start_date=timezone.now(),
            end_date=timezone.now(),
            importance=urgencies[i % 3],
            email=f"user{i+1}@mail.com",
            status=statuses[i % 3],
        )
        apps.append(app)

    # 2 коментарі
    Comment.objects.create(
        text="First comment",
        parent_id=apps[0]
    )

    Comment.objects.create(
        text="Second comment",
        parent_id=apps[1]
    )

    # 2 історії статусів
    StatusHistory.objects.create(
        prev="PENDING",
        new="APPROVED",
        parent_id=apps[0]
    )

    StatusHistory.objects.create(
        prev="APPROVED",
        new="REJECTED",
        parent_id=apps[1]
    )

    return HttpResponse("Seed data created successfully")




@api_view(["GET", "POST"])
def business_trip(request):
    apps = Application.objects.filter(is_deleted=False)
    if request.method == "GET":
        status_filter = request.query_params.get("status")
        search = request.query_params.get("q")
        sort = request.query_params.get("sort")
        if status_filter:
            apps = apps.filter(status=status_filter)
        if search:
            apps = apps.filter(
                Q(purpose__name__icontains=search) |
                Q(description__icontains=search) |
                Q(field__icontains=search) |
                Q(email__icontains=search)
            )
        if sort:
            apps = apps.order_by(sort)
        serializer = AppSerializer(apps, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    elif request.method == "POST":
        serializer = AppSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(["GET"])
def business_trips(request, id):
    app = Application.objects.filter(id=id, is_deleted=False).first()
    if app is None:
        return Response({"error": "Application not found"}, status=status.HTTP_404_NOT_FOUND)
    serializer = AppSerializer(app)
    return Response(serializer.data, status=status.HTTP_200_OK)
@api_view(["PUT"])
def full_edit(request, id):
    app = Application.objects.filter(id=id, is_deleted=False).first()
    if app is None:
        return Response({"error": "Application not found"}, status=status.HTTP_404_NOT_FOUND)
    serializer = AppSerializer(app, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
@api_view(["PATCH"])
def partial_edit(request, id):
    app = Application.objects.filter(id=id, is_deleted=False).first()
    if app is None:
        return Response(
            {"error": "Application not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    serializer = AppSerializer(app, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
@api_view(["DELETE"])
def delete_app(request, id):
    app = Application.objects.filter(id=id, is_deleted=False).first()
    if app is None:
        return Response(
            {"error": "Application not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    app.is_deleted = True
    app.save()
    return Response(status=status.HTTP_204_NO_CONTENT)


# Comments
@api_view(["GET", "POST"])
def comments(request, id):
    app = Application.objects.filter(id=id, is_deleted=False).first()
    if app is None:
        return Response(
            {"error": "Application not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    if request.method == "GET":
        serializer = CommentSerializer(app.comment.all(), many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    elif request.method == "POST":
        serializer = CommentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(parent_id=app)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
# History
@api_view(["GET"])
def history(request, id):
    app = Application.objects.filter(id=id, is_deleted=False).first()
    if app is None:
        return Response(
            {"error": "Application not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    serializer = StatusHistorySerializer(
        app.status_history.all(),
        many=True
    )
    return Response(serializer.data)
# Change status
@api_view(["PATCH"])
def change_status(request, id):
    app = Application.objects.filter(id=id, is_deleted=False).first()
    if app is None:
        return Response(
            {"error": "Application not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    old_status = app.status
    new_status = request.data.get("status")
    app.status = new_status
    app.save()
    StatusHistory.objects.create(
        parent_id=app,
        prev=old_status,
        new=new_status
    )
    return Response({"status": app.status}, status=status.HTTP_200_OK)
# Search
@api_view(["GET"])
def search(request):
    q = request.query_params.get("q", "")
    apps = Application.objects.filter(
        is_deleted=False
    ).filter(
        Q(purpose__name__icontains=q) |
        Q(description__icontains=q) |
        Q(field__icontains=q) |
        Q(email__icontains=q)
    )
    serializer = AppSerializer(apps, many=True)
    return Response(serializer.data)
# Recent
@api_view(["GET"])
def recent(request):
    apps = Application.objects.filter(
        is_deleted=False
    ).order_by("-created_date")[:5]
    serializer = AppSerializer(apps, many=True)
    return Response(serializer.data)
# Random
@api_view(["GET"])
def random_app(request):
    app = Application.objects.filter(
        is_deleted=False
    ).order_by("?").first()
    if app is None:
        return Response(status=status.HTTP_404_NOT_FOUND)
    serializer = AppSerializer(app)
    return Response(serializer.data)
# Count
@api_view(["GET"])
def count(request):
    apps = Application.objects.filter(is_deleted=False)
    return Response({
        "total": apps.count(),
        "by_status": list(
            apps.values("status").annotate(count=Count("id"))
        )
    })
# Filters
@api_view(["GET"])
def filters(request):
    statuses = (
        Application.objects
        .filter(is_deleted=False)
        .values_list("status", flat=True)
        .distinct()
    )
    return Response({
        "statuses": list(statuses)
    })
# Similar
@api_view(["GET"])
def similar(request, id):
    app = Application.objects.filter(
        id=id,
        is_deleted=False
    ).first()
    if app is None:
        return Response(
            {"error": "Application not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    apps = Application.objects.filter(
        status=app.status,
        is_deleted=False
    ).exclude(id=id)
    serializer = AppSerializer(apps, many=True)
    return Response(serializer.data)