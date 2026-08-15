import json
from django.core.management.base import BaseCommand
from api.models import Article, Course, Paragraph, Sentence, WordIpa, Lexeme


class Command(BaseCommand):
    help = "将 data.json（由 reference/data.js 转换）导入 SQLite"

    def handle(self, *args, **options):
        data = json.load(open("data.json", encoding="utf-8"))

        # 清空旧数据（保留课程/文章结构）
        WordIpa.objects.all().delete()
        Sentence.objects.all().delete()
        Paragraph.objects.all().delete()
        Lexeme.objects.all().delete()

        # 段落入默认课程的第一篇文章（沿用迁移 0003 的约定）
        course, _ = Course.objects.get_or_create(
            title="跟打基础课",
            defaults={"description": "默认课程（由数据迁移自动创建）", "sort_order": 1},
        )
        article, _ = Article.objects.get_or_create(
            course=course, title="入门文章", defaults={"description": "默认文章（由数据迁移自动创建）", "sort_order": 1},
        )

        for pi, para in enumerate(data["paragraphs"]):
            p = Paragraph.objects.create(article=article, title=para["title"], sort_order=pi + 1)
            for si, sent in enumerate(para["sentences"]):
                s = Sentence.objects.create(
                    paragraph=p, text=sent["en"], zh=sent["zh"], sort_order=si + 1
                )
                for word, ipa in sent.get("ipa", {}).items():
                    WordIpa.objects.create(sentence=s, word=word, ipa=ipa)
            self.stdout.write(f"  段 {p.sort_order} {p.title}: {p.sentences.count()} 句")

        for word, entry in data["dict"].items():
            Lexeme.objects.create(word=word, pos=entry.get("pos", ""), zh=entry.get("zh", ""))

        self.stdout.write(self.style.SUCCESS(
            f"导入完成：{Paragraph.objects.count()} 段 / {Sentence.objects.count()} 句 "
            f"/ {WordIpa.objects.count()} 音标 / {Lexeme.objects.count()} 词条"
        ))
