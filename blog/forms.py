# blog/forms.py
from django import forms
from django.utils.text import slugify
from .models import Comment, Post
from ckeditor.widgets import CKEditorWidget  # Or CKEditor5Widget for v5
from ckeditor_uploader.widgets import CKEditorUploadingWidget


class ContactForm(forms.Form):
    name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'placeholder': 'Your Name'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': 'Your Email'}))
    subject = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'placeholder': 'Subject'}))
    message = forms.CharField(widget=forms.Textarea(attrs={'placeholder': 'Your Message', 'rows': 5}))


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Write your comment here...',
                'style': 'width: 100%; padding: 10px; border: 1px solid #d1d5db; border-radius: 8px; font-family: inherit;'
            })
        }
        labels = {
            'content': ''
        }


class PostSubmissionForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'content', 'category', 'tags', 'featured_image']
        widgets = {
            'content': CKEditorUploadingWidget(attrs={'class': 'form-control'}),
        }


from django import forms
from django.utils.text import slugify
from ckeditor.widgets import CKEditorWidget
from .models import Post

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'content', 'category', 'tags', 'featured_image']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter post title'}),
            'content': CKEditorUploadingWidget(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'tags': forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
            'featured_image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:  # For edit: Show current image
            if self.instance.featured_image:
                self.fields['featured_image'].help_text = f"Current: {self.instance.featured_image.name}. Leave blank to keep."
        # Optional: Make tags more user-friendly (e.g., if using django-taggit)
        self.fields['tags'].empty_label = "No tags"

    def clean_content(self):
        """Optional: Basic validation for content length/emptiness"""
        content = self.cleaned_data.get('content')
        if content is None or len(content.strip()) < 10:
            raise forms.ValidationError("Content must be at least 10 characters long.")
        return content

    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.slug:
            instance.slug = slugify(instance.title)
        if commit:
            instance.save()
            self.save_m2m()  # For tags
        return instance