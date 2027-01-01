from django.shortcuts import get_object_or_404, render
from .models import Post
from django.views.generic import CreateView, UpdateView, DeleteView 
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.db.models import Q
from .forms import PostForm
from .models import Category, Post, Tag

# @app.route('/')
@login_required
def home(request):
    query = request.GET.get("q", "").strip()
    posts = (
        Post.objects.select_related("author")
        .prefetch_related("categories", "tags")
        .order_by("-created_at")
    )
    selected_category = None
    selected_tag = None

    if query:
        posts = posts.filter(
            Q(title__icontains=query)
            | Q(content__icontains=query)
            | Q(author__username__icontains=query)
            | Q(categories__name__icontains=query)
            | Q(tags__name__icontains=query)
        )

    category_id = request.GET.get("category")
    if category_id:
        selected_category = get_object_or_404(Category, pk=category_id)
        posts = posts.filter(categories=selected_category)

    tag_id = request.GET.get("tag")
    if tag_id:
        selected_tag = get_object_or_404(Tag, pk=tag_id)
        posts = posts.filter(tags=selected_tag)

    posts = posts.distinct()
    paginator = Paginator(posts, 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "blog/home.html",
        {
            "posts": page_obj.object_list,
            "page_obj": page_obj,
            "is_paginated": page_obj.has_other_pages(),
            "query": query,
            "categories": Category.objects.all(),
            "tags": Tag.objects.all(),
            "selected_category": selected_category,
            "selected_tag": selected_tag,
        },
    )


#View Details
@login_required
def post_details(request, pk):
    post = get_object_or_404(Post, pk=pk)
    return render(request, 'blog/post_detail.html', {"post":post})


#New Post
class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = "blog/post_form.html"
    success_url = reverse_lazy("home")

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


#Update 
class PostUpdateView(LoginRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = "blog/post_form.html"
    success_url = reverse_lazy("home")

    def get_queryset(self):
        return super().get_queryset().filter(author=self.request.user)


#Delete 
class PostDeleteView(LoginRequiredMixin, DeleteView):
    model = Post
    template_name = "blog/post_delete.html"
    success_url = reverse_lazy("home")

    def get_queryset(self):
        return super().get_queryset().filter(author=self.request.user)
