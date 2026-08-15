import re

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework import serializers
from .models import (
    Course, Article, Paragraph, Sentence, WordIpa, Lexeme, GenerationJob, TypingStat,
)


class WordIpaSerializer(serializers.ModelSerializer):
    class Meta:
        model = WordIpa
        fields = ["word", "ipa"]


class SentenceSerializer(serializers.ModelSerializer):
    ipas = WordIpaSerializer(many=True, read_only=True)

    class Meta:
        model = Sentence
        fields = ["id", "text", "zh", "sort_order", "ipas"]


class ParagraphSerializer(serializers.ModelSerializer):
    sentences = SentenceSerializer(many=True, read_only=True)

    class Meta:
        model = Paragraph
        fields = ["id", "title", "sort_order", "sentences"]


class ArticleSerializer(serializers.ModelSerializer):
    paragraphs = ParagraphSerializer(many=True, read_only=True)
    user = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = ["id", "title", "description", "sort_order", "user", "paragraphs"]

    def get_user(self, obj):
        if obj.user_id:
            return {"id": obj.user_id, "username": obj.user.username}
        return None


class CourseSerializer(serializers.ModelSerializer):
    articles = ArticleSerializer(many=True, read_only=True)
    owner = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ["id", "title", "description", "sort_order", "owner", "articles"]

    def get_owner(self, obj):
        if obj.owner_id:
            return {"id": obj.owner_id, "username": obj.owner.username}
        return None


class GenerationJobSerializer(serializers.ModelSerializer):
    course = serializers.SerializerMethodField()
    user = serializers.SerializerMethodField()

    class Meta:
        model = GenerationJob
        fields = ["id", "status", "step", "progress", "error", "title", "stats", "course", "user", "created_at"]

    def get_course(self, obj):
        if obj.course_id:
            return {"id": obj.course_id, "title": obj.course.title}
        return None

    def get_user(self, obj):
        if obj.user_id:
            return {"id": obj.user_id, "username": obj.user.username}
        return None


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=50)
    password = serializers.CharField(min_length=4, max_length=64, write_only=True)

    def validate_username(self, v):
        v = v.strip()
        if not re.match(r"^[\w.-]+$", v):
            raise serializers.ValidationError("用户名只能包含字母、数字、下划线、点和横线")
        if User.objects.filter(username__iexact=v).exists():
            raise serializers.ValidationError("该用户名已被注册")
        return v

    def create(self, data):
        return User.objects.create_user(username=data["username"], password=data["password"])


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(username=attrs["username"].strip(), password=attrs["password"])
        if not user:
            raise serializers.ValidationError("用户名或密码错误")
        attrs["user"] = user
        return attrs


class TypingStatSerializer(serializers.ModelSerializer):
    class Meta:
        model = TypingStat
        fields = ["course", "paragraph", "char_ok", "char_tot", "word_ok", "word_tot", "deleted", "duration"]

    def validate(self, attrs):
        if attrs.get("char_tot", 0) <= 0 and attrs.get("word_tot", 0) <= 0:
            raise serializers.ValidationError("无效的统计：字符与单词总数至少一个大于 0")
        if attrs.get("char_ok", 0) > attrs.get("char_tot", 0):
            raise serializers.ValidationError("正确字符不能超过总字符")
        return attrs


class LexemeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lexeme
        fields = ["word", "pos", "zh"]
