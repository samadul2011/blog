from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include, reverse_lazy  # Added reverse_lazy if needed for views
from . import views

urlpatterns = [
    # Homepage (unchanged)
    path('', views.homepage, name='homepage'),
    
    # Post List (NEW - fixes previous 'post_list' error; visit /posts/ to see all)
    path('posts/', views.PostListView.as_view(), name='post_list'),
    
    # Post Detail
    path('post/<slug:slug>/', views.post_detail, name='post_detail'),
    
    # Static Pages
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    
    # Category & Tag Lists
    path('category/<slug:slug>/', views.category_posts, name='category_posts'),
    path('tag/<slug:slug>/', views.tag_posts, name='tag_posts'),
    
    # Search
    path('search/', views.search_posts, name='search_posts'),
    
    # Auth
    path('register/', views.register, name='register'),
    path('accounts/logout/', views.logout_view, name='logout'),
    
    # Post Creation (keep your function view)
    path('create-post/', views.create_post, name='create_post'),
    
    # Submit New (restore this for the reverse; assumes views.submit_post handles new/drafts with rich form)
    path('submit-post/', views.submit_post, name='submit_post'),  # Now defined!
    
    # Post Editing (consolidated under submit-post; unique name to fix duplicate)
    path('submit-post/<slug:slug>/', views.PostUpdateView.as_view(), name='submit_post_edit'),
    
    # Remove the old /post/<slug>/edit/ to avoid conflicts (add back if needed with name='post_edit')
    # path('post/<slug:slug>/edit/', views.PostUpdateView.as_view(), name='post_edit'),
    
    # Topics
    path('topics/<slug:topic>/', views.TopicPostsView.as_view(), name='topic_posts'),
    
    # CKEditor Uploads
    path('ckeditor/', include('ckeditor_uploader.urls')),
]
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)