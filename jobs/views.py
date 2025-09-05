import os
from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from .models import Job, Application
from .forms import JobForm, ApplicationForm
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.views.generic import UpdateView, DeleteView
from django.http import FileResponse, Http404, HttpResponseForbidden
from django.views import View
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView
from notifications.models import Notification
from django.utils.timezone import now
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from .documents import JobDocument

def job_search(request):
    query = request.GET.get('q')
    if query:
        search = JobDocument.search().query("multi_match", query=query, fields=['title', 'description'])
        jobs = search.to_queryset()
    else:
        jobs = JobDocument.search().to_queryset()

    return render(request, 'job/job_list.html', {'jobs': jobs, 'query': query})

class JobListView(ListView):
    model = Job
    template_name = 'job/job_list.html'
    context_object_name = 'jobs'
    paginate_by = 5
    ordering = ['-posted_at']

class JobDetailView(DetailView):
    model = Job
    template_name = 'job/job_detail.html'
    context_object_name = 'job'
    def get_object(self, queryset=None):
        job = super().get_object(queryset)
        user = self.request.user
        if user.is_authenticated:
            Notification.objects.create(
                user=user,
                message=f"You viewed the job: {job.title} at {job.location}",
                created_at=now()
            )

        return job

class JobCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Job
    form_class = JobForm
    template_name = 'job/job_form.html'
    success_url = reverse_lazy('job_list')

    def form_valid(self, form):
        form.instance.employer = self.request.user
        messages.success(self.request, "Job posted successfully.")
        Notification.objects.create(
        user=self.request.user,
        message="Your job has been posted successfully."
)

        return super().form_valid(form)

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_employer
class JobUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Job
    form_class = JobForm
    template_name = 'job/job_form.html'
    success_url = reverse_lazy('job_list')

    def form_valid(self, form):
        messages.success(self.request, "Job updated successfully.")
        Notification.objects.create(
    user=self.request.user,
    message="Your job was updated successfuly"
)

        return super().form_valid(form)

    def test_func(self):
        job = self.get_object()
        return self.request.user == job.employer and self.request.user.is_employer


class JobDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Job
    template_name = 'job/job_confirm_delete.html'
    success_url = reverse_lazy('job_list')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Job deleted.")
        return super().delete(request, *args, **kwargs)

    def test_func(self):
        job = self.get_object()
        return self.request.user == job.employer and self.request.user.is_employer
class ApplyToJobView(LoginRequiredMixin, View):
    def get(self, request, pk):
        job = get_object_or_404(Job, pk=pk)
        form = ApplicationForm()
        return render(request, 'job/apply_form.html', {'form': form, 'job': job})

    def post(self, request, pk):
        job = get_object_or_404(Job, pk=pk)
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.seeker = request.user
            application.save()
            messages.success(request, "Application submitted.")
            Notification.objects.create(
            user=job.employer,
            message=f"{request.user.email} applied to your job '{job.title}'"
)
            return redirect('job_list')
        return render(request, 'job/apply_form.html', {'form': form, 'job': job})
 

@method_decorator(login_required, name='dispatch')
class EmployerDashboardView(TemplateView):
    template_name = 'job/employer_dashboard.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_employer:
            raise PermissionDenied("You are not allowed to access the employer dashboard.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        jobs = Job.objects.filter(employer=self.request.user)
        applications = Application.objects.filter(job__in=jobs).select_related('job', 'seeker')
        context['jobs'] = jobs
        context['applications'] = applications
        return context


@method_decorator(login_required, name='dispatch')
class SeekerDashboardView(TemplateView):
    template_name = 'job/seeker_dashboard.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_seeker:
            raise PermissionDenied("You are not allowed to access the seeker dashboard.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        applications = Application.objects.filter(seeker=self.request.user).select_related('job')
        context['applications'] = applications
        return context

# class JobSearchView(View):
#     def get(self, request):
#         query = request.GET.get("q", "")
#         if query:
#             jobs = JobDocument.search().query("multi_match", query=query, fields=['title', 'description', 'location'])
#             results = [
#                 {
#                     "id": hit.id,
#                     "title": hit.title,
#                     "description": hit.description,
#                     "location": hit.location,
#                 }
#                 for hit in jobs
#             ]
#         else:
#             results = []
#         return JsonResponse(results, safe=False)


