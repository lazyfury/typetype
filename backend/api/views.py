from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Course, Paragraph, Lexeme
from .serializers import CourseSerializer, ParagraphSerializer, LexemeSerializer


class CourseList(generics.ListAPIView):
    """全部课程（嵌套 课程 > 文章 > 段落 > 句子 > 音标）"""
    queryset = Course.objects.all()
    serializer_class = CourseSerializer


class ParagraphList(generics.ListAPIView):
    """全部自然段（含句子、单词音标）"""
    queryset = Paragraph.objects.all()
    serializer_class = ParagraphSerializer


class LexemeList(APIView):
    """词典查询：?word=godot、?words=a,b,c 批量；无参数返回全部"""
    def get(self, request):
        word = request.query_params.get("word")
        words = request.query_params.get("words")
        if word:
            words = word
        if not words:
            qs = Lexeme.objects.all()
            return Response({x.word: LexemeSerializer(x).data for x in qs})
        keys = [w.strip() for w in words.split(",") if w.strip()]
        qs = Lexeme.objects.filter(word__in=keys)
        data = {x.word: LexemeSerializer(x).data for x in qs}
        return Response(data)
