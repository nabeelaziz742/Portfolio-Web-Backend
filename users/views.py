from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Skill, Profile
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .models import Notification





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

@login_required
def edit_profile(request):
    profile = request.user.profile
    all_skills = Skill.objects.all()

    if request.method == 'POST':
        # 🔹 Bio update
        profile.bio = request.POST.get('bio')

        # 🔹 Image update
        image = request.FILES.get('image')
        if image:
            profile.image = image

        # 🔹 IMPORTANT: pehle profile save karo
        profile.save()

        # 🔹 Skills update (ManyToMany)
        skills_ids = request.POST.getlist('skills')

        if skills_ids:  # safety check
            profile.skills.set(skills_ids)
        else:
            profile.skills.clear()  # agar user ne kuch select nahi kiya

        return redirect('dashboard')

    return render(request, 'edit_profile.html', {
        'profile': profile,
        'all_skills': all_skills
    })

def public_profile(request, username):
    user = get_object_or_404(User, username=username)

    # 🔥 ALWAYS ensure profile exists
    profile, created = Profile.objects.get_or_create(user=user)

    projects = user.project_set.all()

    return render(request, 'public_profile.html', {
        'owner': user,
        'profile': profile,
        'projects': projects
    })

@login_required
def follow_user(request, username):
    if request.method == "POST":

        target_user = get_object_or_404(User, username=username)
        profile = target_user.profile

        if request.user == target_user:
            return JsonResponse({'error': 'You cannot follow yourself'})

        if request.user in profile.followers.all():
            profile.followers.remove(request.user)
            followed = False

        else:
            profile.followers.add(request.user)
            followed = True

            # 🔔 notification ONLY on follow
            Notification.objects.create(
                sender=request.user,
                receiver=target_user,
                notification_type='follow',
                text=f"{request.user.username} started following you"
            )

        return JsonResponse({
            'followed': followed,
            'count': profile.followers.count()
        })

    return JsonResponse({'error': 'Invalid request'})

@login_required
def notifications_view(request):
    notifications = request.user.notifications.order_by('-created_at')

    # mark all as read
    notifications.update(is_read=True)

    return render(request, 'notifications.html', {
        'notifications': notifications
    })


@login_required
def like_project(request, id):
    project = get_object_or_404(Project, id=id)

    if request.user in project.likes.all():
        project.likes.remove(request.user)
        liked = False
    else:
        project.likes.add(request.user)
        liked = True

        # 🔔 NOTIFICATION CREATE (YAHAN)
        if request.user != project.owner:
            Notification.objects.create(
                sender=request.user,
                receiver=project.owner,
                notification_type='like',
                post=project,
                text=f"{request.user.username} liked your project"
            )

    return JsonResponse({
        'liked': liked,
        'count': project.likes.count()
    })

@login_required
def followers_list(request, username):
    user = get_object_or_404(User, username=username)
    profile = user.profile

    followers = profile.followers.all()

    return render(request, 'followers.html', {
        'profile_user': user,
        'users': followers,
        'title': 'Followers'
    })


@login_required
def following_list(request, username):
    user = get_object_or_404(User, username=username)

    following = user.following.all()

    return render(request, 'followers.html', {
        'profile_user': user,
        'users': following,
        'title': 'Following'
    })