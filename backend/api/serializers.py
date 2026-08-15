from rest_framework import serializers
from .models import Paragraph, Sentence, WordIpa, Lexeme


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


class LexemeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lexeme
        fields = ["word", "pos", "zh"]
