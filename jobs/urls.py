from django.urls import path
from .views import *
# from .api_views import JobListAPIView
urlpatterns = [
    path('create/', JobCreateView.as_view(), name='job_create'),
    path('apply/<int:pk>/', ApplyToJobView.as_view(), name='apply_to_job'),
    path('job/<int:pk>/edit/', JobUpdateView.as_view(), name='job_edit'),
    path('job/<int:pk>/delete/', JobDeleteView.as_view(), name='job_delete'),
    path('dashboard/employer/', EmployerDashboardView.as_view(), name='employer_dashboard'),
    path('dashboard/seeker/', SeekerDashboardView.as_view(), name='seeker_dashboard'),
        path('jobs/', job_search, name='job_list'),  
    path('jobs/<int:pk>/', JobDetailView.as_view(), name='job_detail'),
        path('', job_search, name='job_list'),
]
#http://127.0.0.1:8000/create
