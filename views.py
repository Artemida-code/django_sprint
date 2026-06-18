"""Views for posts, profiles and comments."""

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import CommentForm, PostForm, UserEditForm
from .models import Category, Comment, Post

User = get_user_model()


def paginate(request, queryset):
    """Return a paginator page object."""
    paginator = Paginator(queryset, settings.BLOG_POSTS_PER_PAGE)
    return paginator.get_page(request.GET.get('page'))


def published_posts():
    """Return posts visible to public visitors."""
    return Post.objects.published().select_related(
        'author',
        'category',
        'location',
    )


def index(request):
    """Render the main page."""
    page_obj = paginate(request, published_posts())
    return render(request, 'blog/index.html', {'page_obj': page_obj})


def category_posts(request, category_slug):
    """Render posts from a published category."""
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True,
    )
    page_obj = paginate(request, published_posts().filter(category=category))
    return render(
        request,
        'blog/category.html',
        {'category': category, 'page_obj': page_obj},
    )


def profile(request, username):
    """Render a user profile and that user's posts."""
    profile_user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=profile_user).select_related(
        'author',
        'category',
        'location',
    )
    if request.user != profile_user:
        posts = posts.filter(
            is_published=True,
            pub_date__lte=timezone.now(),
        ).filter(
            Q(category__isnull=True) | Q(category__is_published=True),
        )
    page_obj = paginate(request, posts)
    return render(
        request,
        'blog/profile.html',
        {'profile': profile_user, 'page_obj': page_obj},
    )


@login_required
def edit_profile(request):
    """Edit the current user's profile."""
    form = UserEditForm(request.POST or None, instance=request.user)
    if form.is_valid():
        form.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/user.html', {'form': form})


def get_post_for_detail(post_id, user):
    """Return a post if the current user may see it."""
    post = get_object_or_404(
        Post.objects.select_related('author', 'category', 'location'),
        pk=post_id,
    )
    if post.author == user:
        return post
    if (
        not post.is_published
        or post.pub_date > timezone.now()
        or (post.category and not post.category.is_published)
    ):
        raise Http404('Post is not available.')
    return post


def post_detail(request, post_id):
    """Render a single post with comments."""
    post = get_post_for_detail(post_id, request.user)
    comments = post.comments.select_related('author')
    form = CommentForm()
    return render(
        request,
        'blog/detail.html',
        {'post': post, 'comments': comments, 'form': form},
    )


@login_required
def create_post(request):
    """Create a new post."""
    form = PostForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        form.save_m2m()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    """Edit a post if the current user is its author."""
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post.id)
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post.id)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    """Delete a post if the current user is its author."""
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post.id)
    form = PostForm(instance=post)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:index')
    return render(request, 'blog/create.html', {'form': form})


@login_required
def add_comment(request, post_id):
    """Add a comment to an existing post."""
    post = get_object_or_404(Post, pk=post_id)
    form = CommentForm(request.POST or None)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
    return redirect('blog:post_detail', post_id=post.id)


def get_comment(post_id, comment_id):
    """Return a comment that belongs to the requested post."""
    return get_object_or_404(
        Comment.objects.select_related('post', 'author'),
        pk=comment_id,
        post_id=post_id,
    )


@login_required
def edit_comment(request, post_id, comment_id):
    """Edit a comment if the current user is its author."""
    comment = get_comment(post_id, comment_id)
    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    form = CommentForm(request.POST or None, instance=comment)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(
        request,
        'blog/comment.html',
        {'form': form, 'comment': comment},
    )


@login_required
def delete_comment(request, post_id, comment_id):
    """Delete a comment if the current user is its author."""
    comment = get_comment(post_id, comment_id)
    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {'comment': comment})
