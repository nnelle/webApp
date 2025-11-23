from cProfile import Profile
from itertools import chain
from urllib import request
from django.shortcuts import get_object_or_404, render, redirect
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from . models import Followers, LikePost, Post, Profile
from django.db.models import Q
from django.http import JsonResponse
import json
import datetime
import requests
import time
import random
from agora_token_builder import RtcTokenBuilder
from .models import RoomMember
import json
from django.views.decorators.csrf import csrf_exempt
from django.utils.cache import patch_cache_control




# Create your views here.

def signup(request):
    if request.method == "POST":
        # Handle signup form submission
        if 'sign_up' in request.POST:
            fnm = request.POST.get("fnm")
            lnm = request.POST.get("lnm")
            mnm = request.POST.get("mnm")
            adrs = request.POST.get("adrs")
            ctznship = request.POST.get("ctznship")
            gender = request.POST.get("gender")
            school = request.POST.get("school")
            phone = request.POST.get("phone")
            emailid = request.POST.get("email")
            pwd = request.POST.get("pwd")
            
            # Check if email already exists
            if User.objects.filter(email=emailid).exists():
                invalid = "Email is already taken"
                return render(request, "loginn.html", {"invalid": invalid})
            
            # Create the user
            my_user = User.objects.create_user(username=emailid, email=emailid, password=pwd)
            my_user.first_name = fnm
            my_user.last_name = lnm
            my_user.save()

            # Create Profile for the user
            try:
                new_profile = Profile.objects.create(
                    user=my_user,
                    middle_name=mnm,
                    address=adrs,
                    citizenship=ctznship,
                    gender=gender,
                    school=school,
                    phone=phone,
                    id_user=my_user.id,
                )
                new_profile.save()
            except Exception as e:
                print(f"Error creating profile: {e}")
                # Handle profile creation failure if necessary

            # Log the user in after creation
            login(request, my_user)
            return redirect("/loginn")  # Redirect to the homepage

        # Handle signin form submission
        elif 'sign_in' in request.POST:
            fnm = request.POST.get("fnm")
            pwd = request.POST.get("pwd")
            
            # Authenticate user
            user = authenticate(request, username=fnm, password=pwd)
            if user is not None:
                login(request, user)
                return redirect("/")  # Redirect to homepage after login
            else:
                invalid = "Invalid credentials"
                return render(request, "loginn.html", {"invalid": invalid})

    return render(request, "loginn.html")  # Render loginn.html by default


@login_required(login_url="/loginn") 
def logout_view(request): 
    logout(request) # this now refers to Django's logout 
    return redirect("/loginn")


@login_required(login_url="/loginn")
def home(request):
    try:
        profile = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        profile = None 
    following_users = Followers.objects.filter(follower=request.user.username).values_list("user", flat=True)
    post = Post.objects.filter(Q(user=request.user.username) | Q(user__in=following_users)).order_by("-created_at")

    context = {
        "post": post,
        "profile": profile 
    }
    
    return render(request, "index.html", context)

@login_required(login_url="/loginn")
def upload(request):

    if request.method == "POST":
        user = request.user.username
        image = request.FILES.get("image_upload")
        caption = request.POST["caption"]

        new_post = Post.objects.create(user=user, image=image, caption=caption)
        new_post.save() 

        return redirect("/")
    else:
        return redirect("/")
    
@login_required(login_url="/loginn")
def likes(request, id):
    if request.method == "GET":
        username = request.user.username
        post = get_object_or_404(Post,id=id)

        like_filter = LikePost.objects.filter(post_id=id, username=username).first()

        if like_filter is None:
            new_like = LikePost.objects.create(post_id=id, username=username)
            post.no_of_likes = post.no_of_likes +1

        else:
            like_filter.delete()
            post.no_of_likes = post.no_of_likes -1

        post.save()

        print(post.id)

        return redirect("/#"+id)


@login_required(login_url="/loginn")
def explore(request):
    post = Post.objects.all().order_by("-created_at")
    profile = Profile.objects.get(user=request.user)

    context = {
        "post" :post,
        "profile" :profile,
    }
    return render(request, "explore.html", context)

@login_required(login_url="/loginn")
def profile(request, id_user):
    # get the user being viewed
    user_object = get_object_or_404(User, username=id_user)
    profile = Profile.objects.get(user=user_object)
    user_profile = Profile.objects.get(user=user_object)

    user_posts = Post.objects.filter(user=id_user).order_by("-created_at")
    user_post_length = user_posts.count()

    follower = request.user.username
    user = id_user

    if Followers.objects.filter(follower=follower, user=user).first():
        follo_unfollow = "Unfollow"
    else:
        follo_unfollow = "Follow"

    user_followers = Followers.objects.filter(user=id_user).count()
    user_following = Followers.objects.filter(follower=id_user).count()

    context = {
        "user_object": user_object,
        "user_profile": user_profile,
        "user_posts": user_posts,
        "user_post_length": user_post_length,
        "profile": profile,
        "follo_unfollow": follo_unfollow,
        "user_followers": user_followers,
        "user_following": user_following,
    }

    # ✅ only process form if it's a POST request
    if request.method == "POST" and request.user.username == id_user:
        image = request.FILES.get("image", user_profile.profileimg)
        bio = request.POST.get("bio", user_profile.bio)  # safe get
        location = request.POST.get("location", user_profile.location)

        user_profile.profileimg = image
        user_profile.bio = bio
        user_profile.location = location
        user_profile.save()

        return redirect("/profile/" + id_user)

    return render(request, "profile.html", context)


@login_required(login_url="/loginn")
def delete(request_id):
    post = Post.object.get(id=id)
    post.delete()

    return redirect("/profile"+request.username)


@login_required(login_url="/loginn")
def search_results(request):
    query = request.GET.get("q")

    user = Profile.objects.filter(user__username__icontains=query)
    posts = Post.objects.filter(caption__icontains=query)

    context = {
        "query": query,
        "user": user,
        "posts": posts,

    }
    return render(request, "search_user.html", context)


def home_post(request, id):
    post = Post.objects.get(id=id)
    profile = Profile.objects.get(user=request.user)

    context = {
        "post": post,
        "profile": profile
    }
    return render(request, "index.html", context)


def follow(request):
    if request.method == "POST":
        follower = request.POST["follower"]
        user = request.POST["user"]

        if Followers.objects.filter(follower = follower, user=user).first():
            delete_follower = Followers.objects.get(follower = follower, user=user)
            delete_follower.save()
            return redirect("/profile/"+user)
    
        else:
            new_follower = Followers.objects.create(follower=follower, user = user)
            new_follower.save()
            return redirect("/profile/"+user)
        
    else:
        return redirect("/")
    

def lobby(request):
    return render(request, 'lobby.html')

def room(request):
    return render(request, 'room.html')


def getToken(request):
    appId = "1ad1c3d380984c8c9969a78fd4323219"
    appCertificate = "83f37653db0e4eeeab78c4aa319141ee"
    channelName = request.GET.get('channel')
    uid = random.randint(1, 230)
    expirationTimeInSeconds = 3600
    currentTimeStamp = int(time.time())
    privilegeExpiredTs = currentTimeStamp + expirationTimeInSeconds
    role = 1

    token = RtcTokenBuilder.buildTokenWithUid(appId, appCertificate, channelName, uid, role, privilegeExpiredTs)

    return JsonResponse({'token': token, 'uid': uid}, safe=False)


@csrf_exempt
def createMember(request):
    data = json.loads(request.body)
    member, created = RoomMember.objects.get_or_create(
        name=data['name'],
        uid=data['UID'],
        room_name=data['room_name']
    )

    return JsonResponse({'name':data['name']}, safe=False)


def getMember(request):
    uid = request.GET.get('UID')
    room_name = request.GET.get('room_name')

    member = RoomMember.objects.get(
        uid=uid,
        room_name=room_name,
    )
    name = member.name
    return JsonResponse({'name':member.name}, safe=False)

@csrf_exempt
def deleteMember(request):
    data = json.loads(request.body)
    member = RoomMember.objects.get(
        name=data['name'],
        uid=data['UID'],
        room_name=data['room_name']
    )
    member.delete()
    return JsonResponse('Member deleted', safe=False)

def News(request):
    import requests
    from datetime import date

    today = date.today().isoformat()
    url = f'https://newsapi.org/v2/everything?q=cricket&from={today}&sortBy=publishedAt&apiKey=2083f73f530e4bd68be6fc672cd27cf6'

    cricket_news = requests.get(url).json()
    print(cricket_news)  # Debugging → check API response in your terminal

    # If 'articles' key not in response → show error
    if "articles" not in cricket_news:
        return render(request, "News.html", {
            "error": cricket_news.get("message", "Failed to fetch news. Please try again later."),
            "mylist": []
        })

    a = cricket_news['articles']
    desc, title, img = [], [], []

    for f in a:
        title.append(f.get('title', 'No Title'))
        desc.append(f.get('description', 'No Description'))
        img.append(f.get('urlToImage', ''))

    mylist = zip(title, desc, img)
    context = {'mylist': mylist}
    return render(request, 'News.html', context)

