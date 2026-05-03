from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Project
from django.contrib import messages
from django.contrib.auth.models import User
from django.shortcuts import render, get_object_or_404, redirect
from .models import Comment
from django.http import JsonResponse
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

# 🌍 Home page (sab projects)
def home(request):
    projects = Project.objects.all().order_by('-created_at')
    return render(request, 'home.html', {'projects': projects})


# 📊 Dashboard (sirf current user ke projects)
@login_required
def dashboard(request):
    projects = Project.objects.filter(user=request.user)
    return render(request, 'dashboard.html', {'projects': projects})


# ➕ Add Project
@login_required
def add_project(request):
    if request.method == "POST":
        title = request.POST.get('title')
        description = request.POST.get('description')
        image = request.FILES.get('image')

        # 🔥 YEH WAHI CODE HAI
        github = request.POST.get('github')
        live = request.POST.get('live')

        Project.objects.create(
            user=request.user,
            title=title,
            description=description,
            image=image,
            github=github,
            live=live
        )

        return redirect('dashboard')

    return render(request, 'add_project.html')


# 👤 Public profile page
def profile(request, username):
    user = User.objects.get(username=username)
    profile = user.profile
    projects = user.project_set.all()

    return render(request, 'projects/profile.html', {
        'profile': profile,
        'projects': projects
    })

def signup(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, "Passwords do not match")
            return redirect('signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('signup')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1
        )

        user.first_name = full_name
        user.save()

        messages.success(request, "Account created successfully")
        return redirect('login')

    return render(request, 'signup.html')

def root_redirect(request):
    return redirect('/accounts/login/')

def dashboard(request):
    user = request.user
    projects = user.project_set.all()

    skill = request.GET.get('skill')

    if skill:
        projects = projects.filter(description__icontains=skill)

    return render(request, 'dashboard.html', {
        'projects': projects
    })

def edit_project(request, id):
    project = get_object_or_404(Project, id=id, user=request.user)

    if request.method == "POST":
        project.title = request.POST.get('title')
        project.description = request.POST.get('description')
        project.github = request.POST.get('github')
        project.live = request.POST.get('live')

        if request.FILES.get('image'):
            project.image = request.FILES.get('image')

        project.save()
        return redirect('dashboard')

    return render(request, 'edit_project.html', {
        'project': project
    })

def delete_project(request, id):
    project = Project.objects.get(id=id, user=request.user)
    project.delete()
    return redirect('dashboard')

def project_detail(request, id):
    project = get_object_or_404(Project, id=id)
    return render(request, 'project_detail.html', {'project': project})

def like_project(request, id):
    project = get_object_or_404(Project, id=id)

    if request.user in project.likes.all():
        project.likes.remove(request.user)
    else:
        project.likes.add(request.user)

        # 🔥 YAHAN LAGANA HAI
        channel_layer = get_channel_layer()

        async_to_sync(channel_layer.group_send)(
            f"user_{project.owner.id}",
            {
                "type": "send_notification",
                "message": f"{request.user.username} liked your project"
            }
        )

    return redirect('project_detail', id=id)

def add_comment(request, id):
    if request.method == "POST":
        project = Project.objects.get(id=id)
        text = request.POST.get('text')

        Comment.objects.create(
            user=request.user,
            project=project,
            text=text
        )

    return redirect(request.META.get('HTTP_REFERER'))

@login_required
def like_project_ajax(request, id):
    project = get_object_or_404(Project, id=id)

    if request.user in project.likes.all():
        project.likes.remove(request.user)
        liked = False
    else:
        project.likes.add(request.user)
        liked = True

    return JsonResponse({
        'liked': liked,
        'total_likes': project.total_likes()
    })

@login_required
def delete_comment(request, id):
    comment = get_object_or_404(Comment, id=id)

    if comment.user == request.user:
        comment.delete()

    return redirect(request.META.get('HTTP_REFERER'))

@login_required
def add_reply(request, id):
    if request.method == "POST":
        parent = Comment.objects.get(id=id)
        text = request.POST.get('text')

        Comment.objects.create(
            user=request.user,
            project=parent.project,
            text=text,
            parent=parent
        )

    return redirect(request.META.get('HTTP_REFERER'))