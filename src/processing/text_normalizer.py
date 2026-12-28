
import re


class TextNormalizer:

    @staticmethod
    def normalize(text: str) -> str:
        """
        Apply safe formatting normalization
        without changing the spoken words.
        """

        if not isinstance(text, str):
            raise TypeError("Input text must be a string.")

        if not text.strip():
            return ""

        # Normalize line endings
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # Remove extra spaces while preserving line breaks
        lines = []

        for line in text.split("\n"):
            line = re.sub(r"[ \t]+", " ", line)
            line = line.strip()
            lines.append(line)

        text = "\n".join(lines)

        # Remove spaces before punctuation
        text = re.sub(r"\s+([،؛.!؟,:;])", r"\1", text)

        # Ensure one space after punctuation when needed
        text = re.sub(r"([،؛.!؟,:;])(?=\S)", r"\1 ", text)

        return text.strip()