from rest_framework import serializers
from .models import Comment,Activity,UserData

class CommentSerial(serializers.ModelSerializer):
    author_name=serializers.ReadOnlyField(source='author.username')

    class Meta:
        model=Comment
        fields=['id','post','author','author_name','content','created_at','updated_at']
        read_only_fields=['author']

class ActivitySerial(serializers.ModelSerializer):
    class Meta:
        model=Activity
        fields='__all__'
        