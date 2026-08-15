from django.db import models
from django.contrib.auth.models import User


class TypingStat(models.Model):
    """单句跟打结果（登录用户上报，用于个人统计与排行榜）"""
    user = models.ForeignKey(User, related_name="typing_stats", on_delete=models.CASCADE)
    course = models.CharField("课程", max_length=200, blank=True)
    paragraph = models.CharField("段落", max_length=200, blank=True)
    char_ok = models.PositiveIntegerField("正确字符", default=0)
    char_tot = models.PositiveIntegerField("总字符", default=0)
    word_ok = models.PositiveIntegerField("正确单词", default=0)
    word_tot = models.PositiveIntegerField("总单词", default=0)
    deleted = models.PositiveIntegerField("删除字符数", default=0)
    duration = models.FloatField("用时(秒)", default=0)
    created_at = models.DateTimeField("时间", auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return f"{self.user} · {self.word_ok}/{self.word_tot} 词"


class Course(models.Model):
    """课程：跟打练习的顶层容器"""
    owner = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="owned_courses", verbose_name="创建者（空=系统默认课程）",
    )
    title = models.CharField("标题", max_length=200)
    description = models.TextField("描述", blank=True)
    sort_order = models.PositiveIntegerField("排序", default=0)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return f"#{self.sort_order} {self.title}"


class Article(models.Model):
    """文章：课程下的分组单元"""
    course = models.ForeignKey(Course, related_name="articles", on_delete=models.CASCADE)
    user = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="articles", verbose_name="创建者（空=系统默认文章）",
    )
    title = models.CharField("标题", max_length=200)
    description = models.TextField("描述", blank=True)
    sort_order = models.PositiveIntegerField("排序", default=0)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return f"{self.course} · {self.title}"


class Paragraph(models.Model):
    """自然段：文章内的跟打单位"""
    article = models.ForeignKey(Article, related_name="paragraphs", on_delete=models.CASCADE)
    title = models.CharField("标题", max_length=200)
    sort_order = models.PositiveIntegerField("排序", default=0)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return f"#{self.sort_order} {self.title}"


class Sentence(models.Model):
    """句子：段落内的跟打单元"""
    paragraph = models.ForeignKey(Paragraph, related_name="sentences", on_delete=models.CASCADE)
    text = models.TextField("英文原句")
    zh = models.CharField("中文语义提示", max_length=500)
    sort_order = models.PositiveIntegerField("排序", default=0)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return f"{self.paragraph} · 句{self.sort_order}"


class WordIpa(models.Model):
    """句子中单词的音标（美式 IPA，LLM 生成）"""
    sentence = models.ForeignKey(Sentence, related_name="ipas", on_delete=models.CASCADE)
    word = models.CharField("单词", max_length=100)
    ipa = models.CharField("音标", max_length=200, blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.word}: {self.ipa}"


class Lexeme(models.Model):
    """词典条目：单词的词性与中文释义"""
    word = models.CharField("单词（小写）", max_length=100, unique=True)
    pos = models.CharField("词性", max_length=50, blank=True)
    zh = models.CharField("释义", max_length=300, blank=True)

    def __str__(self):
        return f"{self.word} [{self.pos}] {self.zh}"


class GenerationJob(models.Model):
    """长文生成课程任务：LLM 直调 + 后台线程执行，前端轮询进度"""
    STATUS_CHOICES = [
        ("queued", "排队中"),
        ("running", "生成中"),
        ("success", "完成"),
        ("error", "失败"),
    ]
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="queued")
    step = models.CharField("当前步骤", max_length=300, blank=True)
    progress = models.PositiveIntegerField("进度百分比", default=0)
    error = models.TextField("错误信息", blank=True)
    title = models.CharField("课程标题", max_length=200)
    text = models.TextField("输入长文")
    course = models.ForeignKey(
        Course, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="generation_jobs", verbose_name="生成的课程",
    )
    user = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="generation_jobs", verbose_name="发起用户",
    )
    stats = models.CharField("结果统计", max_length=200, blank=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return f"#{self.pk} {self.title} [{self.status}]"
