from django.db import models
from django.contrib.auth.models import  User

class UserData(models.Model):
    username=models.CharField(max_length=100,unique=True)
    email=models.EmailField(max_length=100,null=True,blank=True)
    password=models.CharField(max_length=100)
    notifications_enabled=models.BooleanField(default=True)

    def __str__(self):
        return self.username
    
class Profile(models.Model):
    user=models.OneToOneField(UserData,on_delete=models.CASCADE)
    profile_pic=models.ImageField(upload_to='profiles/',null=True,blank=True)

    def __str__(self):
        return f"{self.user.username}'s profile"
    

#Django Blog & image gallery

class Post(models.Model):
    title=models.CharField(max_length=200)
    content=models.TextField()
    author=models.ForeignKey(UserData,on_delete=models.CASCADE)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class Image(models.Model):
    title=models.CharField(max_length=200)
    image=models.ImageField(upload_to='gallery/')
    uploaded_by=models.ForeignKey(UserData,on_delete=models.CASCADE)
    post=models.ForeignKey(Post,on_delete=models.SET_NULL,null=True,blank=True,related_name='images')
    uploaded_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    
class Comment(models.Model):
    post=models.ForeignKey(Post,on_delete=models.CASCADE,related_name='comments')
    author=models.ForeignKey(UserData,on_delete=models.CASCADE)
    content=models.TextField()
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Comment by {self.author.username} on {self.post.title}"
    
class Activity(models.Model):
        action_choices=[
            ('COMMENT','Commented'),
            ('LIKE','Liked'),
            ('POST_CREATED','Created Post'),

        ]

        user=models.ForeignKey(UserData,on_delete=models.CASCADE)
        action_type=models.CharField(max_length=20,choices=action_choices)
        target_id=models.IntegerField()
        target_type=models.CharField(max_length=50)
        created_at=models.DateTimeField(auto_now_add=True)

        class Meta:
            ordering=['-created_at']