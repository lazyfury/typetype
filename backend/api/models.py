from django.db import models


class Paragraph(models.Model):
    """自然段：跟打练习的一级单位"""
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
