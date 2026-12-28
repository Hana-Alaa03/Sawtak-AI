
import json
from pathlib import Path

from src.summarization.openrouter_summarizer import summarize_text


# Use the exact same transcript tested with Gemini
TEST_TRANSCRIPT = """
طيب سريعا كده خلونا فايناليز كام بوينت من التوب بريفرمنس للدسكاشنز للآيديز اللي قدام دلوقتي أول حاجة بالنسبة للتوب بريفرمنس إحنا هنرفع بكرة فورم الفورم دي هتصممت فيها الصور بتاعتكم والآيديز ده هيبقى بالنسبة لنا للـسورس لأن إحنا هنختار منه مرتين توب بريفرمنس طب بالنسبة لنا للسورس، لأن إحنا هنختار منه مرّتين توب پرفورمرز. أول مرّة هيبقى التوب پرفورمرز على اللبس كلّها. أحسن ناس كانت فاللبس، أوريدي هينزلوا. بعد الدسكاشن وبعد ما نخلص الفاينل پروجكت والكلام ده كلّه هيبقى فـ توب ثري على السايكل كلّها، أوريدي هنختارهم منهم برضو. منهم برضو فدي كده أول بوينت بالنسبة للـ توب بيرفورمر
"""


def main():
    if "ضعي هنا" in TEST_TRANSCRIPT:
        raise ValueError("Please insert the original test transcript.")

    print("Testing OpenRouter Summarization...")

    result = summarize_text(TEST_TRANSCRIPT)

    print("\nSummarization Result:")
    print(json.dumps(result, ensure_ascii=False, indent=4))

    output_dir = Path("summarization_results")
    output_dir.mkdir(exist_ok=True)

    output_path = output_dir / "openrouter_glm_result.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=4)

    print(f"\nResult saved to: {output_path}")


if __name__ == "__main__":
    main()
