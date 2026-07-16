"""
URL configuration for BusinessTripSystem project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from blog import views

urlpatterns = [
    # HTML
    path("seed/", views.seed_data),
    path("", views.index, name="index"),
    path("business-trips/", views.get_all, name="trip_list"),
    path("business-trips/new/", views.add_app, name="trip_create"),
    path("business-trips/<int:pk>/", views.get_app, name="trip_detail"),
    path("business-trips/<int:pk>/edit/", views.update_app, name="trip_edit"),
    path("business-trips/<int:pk>/delete/", views.delete_app_view, name="trip_delete"),
    path("business-trips/<int:pk>/status/", views.change_status_view, name="trip_status"),
    path("business-trips/<int:pk>/comment/", views.add_comment, name="add_comment"),

    path("trip-purposes/", views.purpose_list, name="purpose_list"),
    path("trip-purposes/<int:pk>/", views.purpose_detail, name="purpose_detail"),

    # REST API

    # CRUD
    path("api/business-trips/", views.business_trip),
    path("api/business-trips/<int:id>/", views.business_trips),
    path("api/business-trips/<int:id>/put/", views.full_edit),
    path("api/business-trips/<int:id>/patch/", views.partial_edit),
    path("api/business-trips/<int:id>/delete/", views.delete_app),

    # Comments
    path("api/business-trips/<int:id>/comments/", views.comments),

    # History & Status
    path("api/business-trips/<int:id>/history/", views.history),
    path("api/business-trips/<int:id>/status/", views.change_status),

    # Search & Filters
    path("api/business-trips/search/", views.search),
    path("api/business-trips/recent/", views.recent),
    path("api/business-trips/random/", views.random_app),
    path("api/business-trips/count/", views.count),
    path("api/business-trips/filters/", views.filters),
    path("api/business-trips/<int:id>/similar/", views.similar),

    path("admin/", admin.site.urls),
]
handler404 = "blog.views.custom_404"