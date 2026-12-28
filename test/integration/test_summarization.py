
import os
import json
import time
from pathlib import Path

from dotenv import load_dotenv
from google.genai import errors

from src.summarization.gemini_summarizer import (
    summarize_text,
    gemini_client,
)


load_dotenv()


# Same transcript for every model
TEST_TRANSCRIPT = """
بصوا يا شباب سريعا كده قبل ما نقفل الـ ميتينج بتاع الـ سبرينت ده عايزين نـ فايناليز كام بوينت مهمة أوي بخصوص الـ ديمو داي والـ ديدلاينز والـ تاسكس الجديدة فـ ركزوا معايا بالله عليكم عشان محدش يرجع يسأل تاني. أول حاجة إحنا كنا متفقين إن الـ ديدلاين بتاع الـ باج فيكسينج هيبقى يوم التلات الجاي اللي هو تلاتة مارس لأ استنوا ثانية تلاتة مارس ده يوم الإتنين ولا التلات؟ آه سوري يوم التلات أربعة مارس الساعة تمانية بالليل. مين اللي ماسك الحتة دي؟ عندك كريم هيمسك الـ باك إند وأحمد هيعمل الـ إيه بي آي إنتجريشن مع ندى اللي هتظبط الـ يو آي على فيجما. طيب بالنسبة للـ تستينج تيم سلمى ويوسف، انتوا هتستلموا الـ بيلد يوم الأربعاء خمسة مارس الساعة اتناشر الضهر مش الساعة عشرة زي ما قولنا الصبح عشان كريم قال محتاج ساعتين زيادة يراجع الـ داتا بيز والـ ريكويستس اللي بتعمل تايم أوت.

النقطة التانية بخصوص الـ سبميشن بتاع الـ فاينال برزنتيشن والـ ريبو على جيت هاب. يا جماعة بالله عليكم إحنا قايلين تلاتين مرة مفيش حد يرفع الكود من غير ريدمي واضح والـ إيه بي آي كيز محدش يرفعها في الريبو، اللي هيعمل بوش لـ كيز على جيت هاب أوريدي هينقص عشر درجات من التقييم بتاع الـ تيكنيكال لييد. آخر ميعاد لـ تسليم الـ برزنتيشن والـ سلايدز هيبقى يوم الخميس ستة مارس الساعة ستة المغرب، بس خلي بالكم اللي عنده ظروف أو لودد في امتحانات الميدتيرم ممكن يستأذن من باشمهندس طارق ويسلمها يوم السبت تمانية مارس، بس ساعتها مش هيدخل الـ ديمو داي الأولاني اللي يوم الحد تسعة مارس وهيتأجل للـ باتش التانية اللي يوم الخميس تلتاشر مارس ودي مفيهاش جوائز ولا توب برفورمرز.

آخِر حاجة بقى بالنسبة للـ بادجيت والـ سيرفرز، إحنا كنا حاجزين بلان بمية وخمسين دولار في الشهر بس بعد ما حسبنا الـ ترافيك الجديد لقينا إننا هنحتاج نرفعها لـ ميتين وتمانين دولار، لأ استنوا ده بعد الخصم! السعر قبل الخصم كان تلاتمية وتلاتين دولار فـ ندى هتكلم الـ سابورت بكرة عشان تتأكد إن الـ برومو كود شغال قبل ما كريم يدفع بالفيزا. ولو طلع مش شغال خلاص هننزل للـ بلان اللي بـ ميتين دولار ومؤقتاً نوقف الـ كرون جوبز اللي بتعمل سنك كل خمس دقايق ونخليها كل نص ساعة. بس كده، أي حد عنده سؤال يبعت على جروب تيليجرام قبل الساعة حداشر بالليل النهاردة عشان الصبح هنبدأ على طول، ويوسف متنساش تبعتلي لينك الـ دكيومنتيشن بتاع الـ بوستمان كوليكشن النهاردة مش بكرة.
"""


# Get model ID from .env
default_model = os.getenv("GEMINI_MODEL")

if not default_model:
    raise ValueError("No Gemini model configured in .env")

MODEL_IDS = [default_model]


# Show available models for reference
print("\nAvailable Gemini models:")

try:
    for model in gemini_client.models.list():
        print(model.name)
except Exception as error:
    print(f"Could not retrieve model list: {error}")


# Run comparison
results_folder = Path("summarization_results")
results_folder.mkdir(exist_ok=True)


for model_id in MODEL_IDS:

    print("\n" + "=" * 60)
    print("Testing:", model_id)
    print("=" * 60)

    try:
        result = None

        # Retry up to 3 times if Gemini returns 503
        for attempt in range(3):

            try:
                result = summarize_text(
                    transcript=TEST_TRANSCRIPT,
                    model_id=model_id,
                )

                break

            except errors.ServerError as error:

                if error.code != 503 or attempt == 2:
                    raise

                wait_time = 5 * (2 ** attempt)

                print(
                    f"Model is temporarily unavailable (503). "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

        if result is None:
            raise RuntimeError("Summarization failed after all retries.")

        # Prepare output
        output = {
            "model": model_id,
            "result": result,
        }

        safe_model_name = (
            model_id.replace("/", "_").replace(":", "_")
        )

        output_path = (
            results_folder / f"{safe_model_name}.json"
        )

        # Save result
        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(
                output,
                file,
                ensure_ascii=False,
                indent=4,
            )

        print("\nSummarization Result:")
        print(
            json.dumps(
                result,
                ensure_ascii=False,
                indent=4,
            )
        )

        print(f"\nSaved to: {output_path}")

    except Exception as error:
        print(f"Error testing {model_id}: {error}")
