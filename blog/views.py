from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Q
from django.core.paginator import Paginator
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.utils import timezone
from datetime import timedelta
from .models import Post, Category, Tag  # Add Comment if used
from .forms import ContactForm, CommentForm, PostForm  # PostSubmissionForm if needed for drafts

def is_staff(user):
    return user.is_staff

# Auth Views
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            email = request.POST.get('email')
            if email:
                user.email = email
            user.save()
            login(request, user)
            return redirect('homepage')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'You have been logged out.')
        return redirect('homepage')
    if request.user.is_authenticated:
        logout(request)
    return redirect('homepage')

# Static Pages
def about(request):
    return render(request, 'about.html')

def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data['name']
            email = form.cleaned_data['email']
            subject = form.cleaned_data['subject']
            message = form.cleaned_data['message']
            send_mail(
                subject=f"Contact Form: {subject}",
                message=f"From: {name} ({email})\n\n{message}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.DEFAULT_FROM_EMAIL],
            )
            messages.success(request, 'Thank you for your message! I will get back to you soon.')
            return render(request, 'contact.html', {'form': ContactForm()})
    else:
        form = ContactForm()
    return render(request, 'contact.html', {'form': form})

# Post List & Detail
def homepage(request):
    posts = Post.objects.all().order_by('-published_date')
    paginator = Paginator(posts, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'blog/homepage.html', {'page_obj': page_obj})

class PostListView(ListView):
    model = Post
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'
    paginate_by = 10

    def get_queryset(self):
        queryset = Post.objects.filter(published_date__lte=timezone.now())
        if not self.request.user.is_superuser:
            queryset = queryset.filter(author=self.request.user)
        return queryset.order_by('-published_date')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['full_width'] = False  # Blog lists use sidebar
        return context

def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug)
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.warning(request, 'You must be logged in to comment.')
            return redirect('login')
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            messages.success(request, 'Your comment has been added!')
            return redirect('post_detail', slug=slug)
    else:
        form = CommentForm()
    return render(request, 'blog/post_detail.html', {
        'post': post,
        'form': form,
    })

# Category, Tag, Search
def category_posts(request, slug):
    category = get_object_or_404(Category, slug=slug)
    cutoff_date = timezone.now() - timedelta(days=365)
    posts = Post.objects.filter(
        category=category,
        published_date__gte=cutoff_date
    ).select_related('author').prefetch_related('tags').order_by('-published_date')
    paginator = Paginator(posts, 5)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    context = {
        'category': category,
        'page_obj': page_obj,
        'recent_count': posts.count(),
    }
    return render(request, 'blog/category_posts.html', context)

def tag_posts(request, slug):
    tag = get_object_or_404(Tag, slug=slug)
    posts = Post.objects.filter(tags=tag).order_by('-published_date')
    paginator = Paginator(posts, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'blog/tag_posts.html', {'tag': tag, 'page_obj': page_obj})

def search_posts(request):
    query = request.GET.get('q', '').strip()
    posts = []
    if query:
        posts = Post.objects.filter(
            Q(title__icontains=query) | Q(content__icontains=query)
        ).distinct().order_by('-published_date')
    paginator = Paginator(posts, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'blog/search_results.html', {
        'page_obj': page_obj,
        'query': query
    })

# Topic View (Tag-Based)
class TopicPostsView(ListView):
    model = Post
    template_name = 'blog/topic_posts.html'
    context_object_name = 'posts'
    paginate_by = 10

    def get_queryset(self):
        topic = self.kwargs['topic']
        return Post.objects.filter(tags__slug=topic).order_by('-published_date')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['full_width'] = False  # Sidebar for lists
        return context

# Post Creation/Editing (Full-Width for Rich Editor)
class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/post_form.html'
    success_url = reverse_lazy('post_list')

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['full_width'] = True  # Full-width like admin
        return context

class PostUpdateView(LoginRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/post_form.html'
    success_url = reverse_lazy('post_list')

    def get_queryset(self):
        return Post.objects.filter(author=self.request.user)

    def form_valid(self, form):
        form.instance.updated_date = timezone.now()
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['full_width'] = True  # Full-width for editing
        return context

# Staff-Only Create (Admin-Like)
@user_passes_test(is_staff)
def create_post(request):
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            form.save_m2m()
            return redirect('homepage')
    else:
        form = PostForm()
    return render(request, 'blog/post_form.html', {'form': form, 'full_width': True})

# User Submissions (Drafts/Review)
@login_required
def submit_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)  # Use PostForm for rich editing
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.published_date = timezone.now()  # Or set status='pending' for review
            post.save()
            form.save_m2m()  # For tags
            messages.success(request, 'Your post has been submitted for review!')
            return redirect('post_list')
    else:
        form = PostForm()
    return render(request, 'blog/post_form.html', {'form': form, 'full_width': True})  # Shared template, full-width

@login_required
def my_submissions(request):
    posts = Post.objects.filter(author=request.user).exclude(status='approved')  # Assuming status field
    return render(request, 'blog/my_submissions.html', {'posts': posts})