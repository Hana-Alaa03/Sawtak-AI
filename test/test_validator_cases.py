
from src.summarization.validator import validate_summary


transcript = """
ابعتلي التقرير يوم الخميس.
الميزانية حوالي 5000 جنيه.
أنا اتصدمت من أحداث الرواية.
"""


def make_result(key_point, quote, number):
    return {
        "summary": "اختبار",
        "key_points": [
            {
                "text": key_point,
                "evidence_quote": quote,
            }
        ],
        "decisions": [],
        "action_items": [],
        "dates_and_deadlines": [],
        "important_numbers": [
            {
                "value": number,
                "context": "الميزانية",
                "evidence_quote": "الميزانية حوالي 5000 جنيه.",
            }
        ],
        "uncertain_items": [],
    }


test_cases = [
    {
        "name": "Correct information",
        "result": make_result(
            "إرسال التقرير يوم الخميس",
            "ابعتلي التقرير يوم الخميس.",
            "5000 جنيه",
        ),
    },
    {
        "name": "Unsupported interpretation",
        "result": make_result(
            "المتحدثة لم تتوقع أحداث الرواية",
            "أنا اتصدمت من أحداث الرواية.",
            "5000 جنيه",
        ),
    },
    {
        "name": "Wrong number",
        "result": make_result(
            "إرسال التقرير يوم الخميس",
            "ابعتلي التقرير يوم الخميس.",
            "8000 جنيه",
        ),
    },
]


for case in test_cases:

    report = validate_summary(
        summary_result=case["result"],
        transcript=transcript,
    )

    print("\n" + "=" * 50)
    print(case["name"])
    print("Overall:", report["overall_status"])

    for check in report["checks"]:
        print(
            check["category"],
            check["field"],
            "=>",
            check["status"],
            "|",
            check["reason"],
        )
