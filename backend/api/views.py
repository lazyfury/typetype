from collections import defaultdict
from datetime import date, timedelta
import threading

from django.utils import timezone

from django.contrib.auth.models import User
from django.db.models import Count, F, FloatField, Q, Sum
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .generation import MAX_CHARS, run_generation
from .models import Course, Paragraph, Lexeme, GenerationJob, TypingStat
from .serializers import (
    CourseSerializer,
    ParagraphSerializer,
    LexemeSerializer,
    GenerationJobSerializer,
    RegisterSerializer,
    LoginSerializer,
    TypingStatSerializer,
)


class CourseList(generics.ListAPIView):
    """全部课程（嵌套 课程 > 文章 > 段落 > 句子 > 音标）。
    匿名：仅系统默认课程；登录：默认课程 + 自己生成的课程。"""
    serializer_class = CourseSerializer

    def get_queryset(self):
        qs = Course.objects.all()
        user = self.request.user
        if user.is_authenticated:
            return qs.filter(Q(owner__isnull=True) | Q(owner=user))
        return qs.filter(owner__isnull=True)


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


class GenerateStart(APIView):
    """POST /api/generate/ {title?, text} → 创建任务并后台线程执行（仅登录用户，避免匿名消耗 LLM 额度）"""
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        text = (request.data.get("text") or "").strip()
        if len(text) < 50:
            return Response({"error": "文本太短：请至少粘贴 50 个字符"}, status=400)
        if len(text) > MAX_CHARS:
            return Response({"error": f"文本过长：上限 {MAX_CHARS} 字符"}, status=400)
        title = (request.data.get("title") or "").strip()[:200]
        if not title:
            title = f"新课程 {date.today().strftime('%m-%d %H:%M')}"
        job = GenerationJob.objects.create(title=title, text=text, user=request.user)
        threading.Thread(target=run_generation, args=(job.pk,), daemon=True).start()
        return Response(GenerationJobSerializer(job).data, status=201)


class GenerateStatus(APIView):
    """GET /api/generate/jobs/<id>/ → 任务进度"""
    def get(self, request, pk):
        job = get_object_or_404(GenerationJob, pk=pk)
        return Response(GenerationJobSerializer(job).data)


# ---------- 账号 / 统计 / 排行榜 ----------

def _user_stats(user):
    """用户的累计统计（与排行榜口径一致）"""
    agg = user.typing_stats.aggregate(
        total_words=Coalesce(Sum("word_tot"), 0),
        total_ok_words=Coalesce(Sum("word_ok"), 0),
        total_chars=Coalesce(Sum("char_tot"), 0),
        total_ok_chars=Coalesce(Sum("char_ok"), 0),
        total_time=Coalesce(Sum("duration"), 0.0, output_field=FloatField()),
        total_deleted=Coalesce(Sum("deleted"), 0),
        sessions=Count("id"),
    )
    total = agg["total_chars"] + agg["total_deleted"]
    agg["error_rate"] = round(agg["total_deleted"] / total * 100, 1) if total else 0
    agg["net_accuracy"] = round(agg["total_ok_chars"] / total * 100, 1) if total else 0
    agg["accuracy"] = round(agg["total_ok_chars"] / agg["total_chars"] * 100, 1) if agg["total_chars"] else 0
    agg["wpm"] = round(agg["total_words"] / (agg["total_time"] / 60), 1) if agg["total_time"] > 0 else 0
    return agg


def _auth_payload(user):
    token, _ = Token.objects.get_or_create(user=user)
    return {"token": token.key, "user": {"id": user.id, "username": user.username}}


class RegisterView(APIView):
    """POST /api/auth/register/ {username, password} → 注册并返回 token"""
    def post(self, request):
        ser = RegisterSerializer(data=request.data)
        if not ser.is_valid():
            return Response({"error": "；".join(str(e[0]) for e in ser.errors.values())}, status=400)
        user = ser.save()
        return Response(_auth_payload(user), status=201)


class LoginView(APIView):
    """POST /api/auth/login/ {username, password} → 返回 token"""
    def post(self, request):
        ser = LoginSerializer(data=request.data)
        if not ser.is_valid():
            return Response({"error": "；".join(str(e[0]) for e in ser.errors.values())}, status=400)
        return Response(_auth_payload(ser.validated_data["user"]))


class LogoutView(APIView):
    """POST /api/auth/logout/ → 吊销当前 token"""
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request.auth.delete()
        return Response({"ok": True})


class MeView(APIView):
    """GET /api/me/ → 用户信息 + 累计统计 + 近 14 天趋势 + 最近练习记录"""
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        stats = _user_stats(user)

        # 近 14 天每日练习量（无记录的天补 0，方便前端画趋势图）
        today = timezone.localdate()
        since = today - timedelta(days=13)
        rows = user.typing_stats.filter(created_at__date__gte=since)
        daily_map = defaultdict(lambda: {"words": 0, "sessions": 0})
        for r in rows:
            d = timezone.localtime(r.created_at).date()
            daily_map[d]["words"] += r.word_tot
            daily_map[d]["sessions"] += 1
        daily = []
        for i in range(13, -1, -1):
            d = since + timedelta(days=i)
            e = daily_map.get(d, {"words": 0, "sessions": 0})
            daily.append({
                "date": d.strftime("%m-%d"),
                "label": "今天" if d == today else "昨天" if d == today - timedelta(days=1) else f"周{'一二三四五六日'[d.weekday()]}",
                "words": e["words"],
                "sessions": e["sessions"],
            })

        # 最近练习记录
        recent = [
            {
                "id": r.id,
                "course": r.course,
                "paragraph": r.paragraph,
                "word_ok": r.word_ok,
                "word_tot": r.word_tot,
                "char_ok": r.char_ok,
                "char_tot": r.char_tot,
                "deleted": r.deleted,
                "duration": r.duration,
                "time": timezone.localtime(r.created_at).strftime("%m-%d %H:%M"),
            }
            for r in user.typing_stats.order_by("-id")[:10]
        ]

        return Response({
            "user": {
                "id": user.id,
                "username": user.username,
                "joined": user.date_joined.strftime("%Y-%m-%d"),
            },
            "stats": stats,
            "daily": daily,
            "recent": recent,
        })


class StatsView(APIView):
    """POST /api/stats/ → 上报一句跟打结果，返回最新累计统计"""
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        ser = TypingStatSerializer(data=request.data)
        if not ser.is_valid():
            return Response({"error": "；".join(str(e[0]) for e in ser.errors.values())}, status=400)
        TypingStat.objects.create(user=request.user, **ser.validated_data)
        return Response({"stats": _user_stats(request.user)}, status=201)


class LeaderboardView(APIView):
    """GET /api/leaderboard/ → 排行榜（按总词数），登录时附当前用户排名"""
    authentication_classes = [TokenAuthentication]

    def get(self, request):
        rows = (
            User.objects.annotate(
                total_words=Coalesce(Sum("typing_stats__word_tot"), 0),
                total_chars=Coalesce(Sum("typing_stats__char_tot"), 0),
                total_ok_chars=Coalesce(Sum("typing_stats__char_ok"), 0),
                total_time=Coalesce(Sum("typing_stats__duration"), 0.0, output_field=FloatField()),
                sessions=Count("typing_stats"),
            )
            .filter(total_words__gt=0)
            .order_by("-total_words", "-total_chars")
        )
        top = []
        me = None
        for rank, u in enumerate(rows, start=1):
            item = {
                "rank": rank,
                "username": u.username,
                "total_words": u.total_words,
                "total_chars": u.total_chars,
                "sessions": u.sessions,
                "accuracy": round(u.total_ok_chars / u.total_chars * 100, 1) if u.total_chars else 0,
                "wpm": round(u.total_words / (u.total_time / 60), 1) if u.total_time > 0 else 0,
            }
            if rank <= 20:
                top.append(item)
            if request.user.is_authenticated and u.id == request.user.id:
                me = item
        return Response({"top": top, "me": me})
