import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from app.models import UserData, Profile
from django.shortcuts import render,get_object_or_404,redirect
from django.contrib.auth.hashers import make_password,check_password
from django.contrib.auth.decorators import login_required
from app.models import Post,Image
from django.core.paginator import Paginator
from rest_framework import viewsets,filters,status
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.core.mail import send_mail
from .models import Comment,Activity,UserData,Post,Image,Profile
from .serializer import CommentSerial,ActivitySerial
from django.utils.decorators import method_decorator
from rest_framework import viewsets


@csrf_exempt
def signup_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        if UserData.objects.filter(username=data['username']).exists():
            return JsonResponse({"error": "Username already exists"}, status=400)
        
        user = UserData.objects.create(
            username=data['username'], 
            password=make_password(data['password']), 
            email=data.get('email', '')
        )
        Profile.objects.create(user=user)
        return JsonResponse({"message": "User created successfully"}, status=201)

@csrf_exempt
def login_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        try:
           user = UserData.objects.get(username=data['username'])
           if check_password(data['password'],user.password):
               request.session['user_id']=user.id
               return JsonResponse({"message": "Login successful"})
           return JsonResponse({"error": "Invalid credentials"},status=401)
        except UserData.DoesNotExist:
            return JsonResponse({"error": "User not found"},status=404)

@csrf_exempt
def logout_view(request):
    if request.method=='POST' or request.mehos=='GET':
        request.session.flush()
        redirect('/login/')
        return JsonResponse({"message": "Loggedout successfully"})

@csrf_exempt
def profile_view(request):
    user_id=request.session.get('user_id')
    if not user_id:
        return JsonResponse({"error": "Please login first"}, status=401)
    
    user = UserData.objects.get(id=user_id)
    profile, created=Profile.objects.get_or_create(user=user)

    if request.method=='GET':
        return JsonResponse({
            "username":user.username,
            "email":user.email,
            "profile_pic":profile.profile_pic.url if profile.profile_pic else None

        })

    if request.method == 'POST':
            user.username=request.POST.get('username',user.username)
            user.email = request.POST.get('email', user.email)
            
            if 'profile_pic' in request.FILES:
                profile.profile_pic = request.FILES['profile_pic']
            user.save()
            profile.save()
            return JsonResponse({"message":"Profile updated successfully"})

def index_page(request):
    return render(request, 'index.html')


@csrf_exempt
def change_password(request):
    if request.method == 'POST':
        user_id=request.session.get('user_id')
        if not user_id:
           return JsonResponse({"error": "Login required"}, status=401)

        data = json.loads(request.body)
        user=UserData.objects.get(id=user_id)
        new_pass=data.get('new_password')
        if new_pass:
            user.password=make_password(data.get(('new_password')))
            user.save()
            return JsonResponse({"message": "Password changed successfully"})        


# Blog Api

@csrf_exempt
# @login_required
def create_post(request):
    if request.method == 'POST':
        user_id=request.session.get('user_id')
        if not user_id:
            return JsonResponse({"eroor": "Login required"},ststus=401)
        
        try:
            data=json.loads(request.body)
            user=UserData.objects.get(id=user_id)
            post=Post.objects.create(
                title=data['title'],
                content=data['content'],
                author=user
            )
            return JsonResponse({"status": "success",
                                 "post": {
                                     "id": post.id,
                                     "title":post.title,
                                     "content":post.content,
                                     "author":post.author.username,
                                     "created_at":post.created_at.strftime("%Y-%m-%dT%H:%M:%SZ")
                                 }},status=201)
        except Exception as e :
            return JsonResponse({"error": str(e)},status=400)
@csrf_exempt
def list_posts(request):
        try:
            posts = Post.objects.all()
            posts_data = []
        
            for p in posts:
                    posts_data.append({
                        "id": p.id,
                        "title": p.title,
                        "content":p.content,
                        "author": p.author.username if p.author else "Anonymous",
                        "created_at": p.created_at.strftime("%Y-%m-%d T%H:%M:%SZ") 
                    })
        
            return JsonResponse(posts_data,safe=False, status=200)
        except Exception as e:
            return JsonResponse({"error":str(e)},status=400)

@csrf_exempt
def get_by_id(request, id):
    try:
        post = get_object_or_404(Post,id=id)
        return JsonResponse({
            "status": "success",
            "post": {
                "id": post.id,
                "title": post.title,
                "content": post.content,
                "author": post.author.username,
                "created_at": post.created_at.strftime("%Y-%m-%dT%H:%M:%SZ")
            }
        }, status=200)
    except Exception as e:
        return JsonResponse({"error":"User not found"})

@csrf_exempt
def update_post(request,id):
    if request.method == 'POST':
        try:
            post = Post.objects.get(id=id)
            data = json.loads(request.body)
            post.title=data.get('title',post.title)
            post.content=data.get('content',post.content)
            post.save()
            return JsonResponse({"message": "Post updated successfully"})
        except Exception as e:
            return JsonResponse({
                "status":"error",
                "message":"You are not authorized to edit this post."
            }, status=400)

@csrf_exempt
def delete_post(request, id):
    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({"error": "Login required"}, status=401)

    post = get_object_or_404(Post, id=id)
    if post.author.id != user_id:
        return JsonResponse({"error": "Unauthorized delete attempt"}, status=403)

    if request.method == 'POST':
        post.delete()
        return JsonResponse({"message": "Post deleted successfully"}, status=204)

#Image

@csrf_exempt
def upload_image(request):
    if request.method == 'POST':
        user_id = request.session.get('user_id')
        if not user_id:
            return JsonResponse({"error": "Login required"}, status=401)
        title = request.POST.get('title')
        image_file = request.FILES.get('image')

        if not image_file:
            return JsonResponse({
                 "status": "error",
                 "message": "No file uploaded"
            }, status=400)

        user = UserData.objects.get(id=user_id)
        image_obj = Image.objects.create(
            title=title,
            image=image_file,
            uploaded_by=user
        )

        return JsonResponse({
            "status": "success",
            "image": {
                "id": image_obj.id,
                "title": image_obj.title,
                "image_url": image_obj.image.url,
                "uploaded_by": image_obj.uploaded_by.username,
                "post_id": image_obj.post.id if image_obj.post else None,
                "uploaded_at": image_obj.uploaded_at.strftime("%Y-%m-%dT%H:%M:%SZ")
            }
        }, status=201)
    
def list_images(request):
    image_list=Image.objects.all().order_by('-uploaded_at')
    paginator=Paginator(image_list,10)
    page_number=request.GET.get('page',1)
    page_obj=paginator.get_page(page_number)
    data=[{
        "id": img.id,
        "title": img.title,
        "url": img.image.url,
        "uploaded_by":img.uploaded_by.username,
        "uploaded_at": img.uploaded_at.strftime("%Y-%m-%dT%H:%M:%SZ")
    
    } for img in page_obj]
    
    return JsonResponse({
        "statsu":"success",
        "images":data,
        "pagination": {
            "current_page": page_obj.number,
            "total_pages": paginator.num_pages,
            "total_images": paginator.count
        }
    },status=200)

@csrf_exempt
def update_image(request,id):
    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({"error": "Login required"}, status=401)

    image_obj = get_object_or_404(Image, id=id)
    if image_obj.uploaded_by.id != user_id:
        return JsonResponse({
            "status":"error",
            "message": "You are not authorized to update this image"
            }, status=403)

    if request.method =='POST':
        image_obj.title = request.POST.get('title', image_obj.title)
        if request.FILES.get('image'):
            image_obj.image = request.FILES.get('image')
        image_obj.save()
        return JsonResponse({"message": "Image updated successfully"},status=200)

@csrf_exempt
def delete_image(request, id):
    user_id = request.session.get('user_id')
    image_obj = get_object_or_404(Image, id=id)
    if image_obj.uploaded_by.id == user_id:
        image_obj.delete()
        return JsonResponse({"message": "Image deleted"}, status=200)
    return JsonResponse({
        "status":"error",
        "message": "You are not authorized to delete this image."}, status=403)


def gallery_view(request, id):
    image = get_object_or_404(Image, id=id)
    
    return JsonResponse({
        "status": "success",
        "image": {
            "id": image.id,
            "title": image.title,
            "image_url": image.image.url,
            "uploaded_by": image.uploaded_by.username,
            "uploaded_at": image.uploaded_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "post_id": image.post.id if image.post else None
        }
    })

#front-end

def list_posts(request):
    posts = Post.objects.all().order_by('-created_at')
    return render(request, 'blog_list.html', {'posts': posts})

def list_images(request):
    image_list = Image.objects.all().order_by('-uploaded_at')
    paginator = Paginator(image_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'gallery.html', {'page_obj': page_obj})

#Custom Pagination

class StandardResultsSetPagination(PageNumberPagination):
    page_size=10
    page_size_query_param='page_size'

class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all().order_by('-created_at')
    serializer_class = CommentSerial
    pagination_class = StandardResultsSetPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ['content','author__username']

    def perform_create(self, serializer):
        user_id = self.request.session.get('user_id')
        user = UserData.objects.get(id=user_id)
        comment = serializer.save(author=user)
        
        Activity.objects.create(
            user=user, 
            action_type='COMMENT', 
            target_id=comment.post.id, 
            target_type='Post'
        )

        post_author = comment.post.author
        if post_author.notifications_enabled and post_author.email:
            send_mail(
                'New Comment on your Post',
                f'{user.username} commented: {comment.content}',
                'noreply@yourblog.com',
                [post_author.email],
                fail_silently=True,
            )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.author.id != request.session.get('user_id'):
            return Response({"error": "Unauthorized"}, status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)

class ActivityViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Activity.objects.all()
    serializer_class = ActivitySerial
    pagination_class = StandardResultsSetPagination

@csrf_exempt
def toggle_notifications(request):
    user_id = request.session.get('user_id')
    if request.method == 'POST' and user_id:
        user = UserData.objects.get(id=user_id)
        user.notifications_enabled = not user.notifications_enabled
        user.save()
        return JsonResponse({"notifications_enabled": user.notifications_enabled})
    return JsonResponse({"error": "Invalid request"}, status=400)

def comment_page(request):
    return render(request, 'comment.html')

@method_decorator(csrf_exempt, name='dispatch') 
class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerial

    def perform_create(self, serializer):
        user_id = self.request.session.get('user_id', 1) 
        user = UserData.objects.get(id=user_id)
        serializer.save(author=user)