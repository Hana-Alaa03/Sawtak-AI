
from src.summarization.validator import validate_summary


transcript = """
ابعتلي التقرير يوم الخميس.
هراجع الملف بعد يومين.
الميزانية حوالي 5000 جنيه.
"""


def make_result(action, date, owner=None):
    return {
        "summary": "اختبار التحقق",
        "key_points": [],
        "decisions": [],

        "action_items": [
            {
                "task": action,
                "owner": owner,
                "deadline": "يوم الخميس",
                "evidence_quote": "ابعتلي التقرير يوم الخميس.",
            }
        ],

        "dates_and_deadlines": [
            {
                "date_or_time": date,
                "event": "مراجعة الملف",
                "evidence_quote": "هراجع الملف بعد يومين.",
            }
        ],

        "important_numbers": [],
        "uncertain_items": [],
    }


test_cases = [
    {
        "name": "Correct action and relative date",
        "result": make_result(
            action="إرسال التقرير",
            date="بعد يومين",
            owner=None,
        ),
    },
    {
        "name": "Invented action owner",
        "result": make_result(
            action="إرسال التقرير",
            date="بعد يومين",
            owner="أحمد",
        ),
    },
    {
        "name": "Wrong date",
        "result": make_result(
            action="إرسال التقرير",
            date="يوم الجمعة",
            owner=None,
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
