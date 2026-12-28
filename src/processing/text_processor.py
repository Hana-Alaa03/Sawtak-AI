
import os
import re
import unicodedata

from google import genai
from google.genai import types

from src.processing.text_normalizer import TextNormalizer
from src.processing.prompts import (
    TEXT_REVIEW_SYSTEM_PROMPT,
    build_review_prompt
)


class TextProcessor:

    def __init__(self):

        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model_name = os.getenv("GEMINI_MODEL")

        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is missing.")

        if not self.model_name:
            raise ValueError("GEMINI_MODEL is missing.")

        self.client = genai.Client(
            api_key=self.api_key
        )

        self.normalizer = TextNormalizer()

    @staticmethod
    def _normalize_word(word: str) -> str:
        """
        Normalize harmless Arabic orthographic variations
        for comparison purposes only.
        """

        # Unicode normalization
        word = unicodedata.normalize("NFKC", word)

        # Remove Arabic diacritics
        word = re.sub(
            r"[\u064B-\u065F\u0670]",
            "",
            word
        )

        # Remove Tatweel
        word = word.replace("\u0640", "")

        # Normalize Alef variations
        word = re.sub(r"[أإآٱ]", "ا", word)

        # Normalize Alef Maksura
        word = word.replace("ى", "ي")

        # Normalize common Arabic letter variants
        word = word.replace("ؤ", "و")
        word = word.replace("ئ", "ي")

        return word

    @classmethod
    def _get_words(cls, text: str) -> list:
        """
        Extract words and numbers, ignoring punctuation.
        """

        words = re.findall(
            r"[A-Za-z0-9_]+|[\u0600-\u06FF]+",
            text
        )

        return [
            cls._normalize_word(word)
            for word in words
        ]

    @classmethod
    def validate_review(
        cls,
        original_text: str,
        reviewed_text: str
    ) -> bool:
        """
        Accept only if normalized words remain identical
        in count and order.
        """

        if not isinstance(reviewed_text, str):
            return False

        if not reviewed_text.strip():
            return False

        original_words = cls._get_words(original_text)
        reviewed_words = cls._get_words(reviewed_text)

        return (
            bool(original_words)
            and original_words == reviewed_words
        )

    def process(self, raw_transcript: str) -> dict:
        """
        Normalize and review an ASR transcript.

        The original ASR transcript is never modified.
        """

        if not isinstance(raw_transcript, str):
            raise TypeError("Transcript must be a string.")

        if not raw_transcript.strip():
            raise ValueError("Transcript is empty.")

        # Step 1: Safe normalization
        normalized_text = self.normalizer.normalize(
            raw_transcript
        )

        # Step 2: Gemini contextual review
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=build_review_prompt(normalized_text),
            config=types.GenerateContentConfig(
                system_instruction=TEXT_REVIEW_SYSTEM_PROMPT,
                temperature=0
            )
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        reviewed_text = response.text.strip()

        # Step 3: Validate the result
        is_valid = self.validate_review(
            normalized_text,
            reviewed_text
        )

        # Step 4: Accept or reject the suggestion
        if is_valid:

            processed_text = reviewed_text
            review_status = "accepted"
            requires_manual_review = False

        else:

            processed_text = normalized_text
            review_status = "needs_review"
            requires_manual_review = True

        # Debug information
        print("\n===== GEMINI SUGGESTION =====")
        print(reviewed_text)

        print("\n===== VALIDATION RESULT =====")
        print(is_valid)

        print("\n===== REVIEW STATUS =====")
        print(review_status)

        return {
            "raw_transcript": raw_transcript,
            "normalized_transcript": normalized_text,
            "suggested_transcript": reviewed_text,
            "processed_transcript": processed_text,
            "review_status": review_status,
            "requires_manual_review": requires_manual_review
        }
