
from src.summarization.validator import validate_summary

transcript = """
ابعتلي التقرير يوم الخميس.
هراجع الملف بعد يومين.
"""


def make_result(task, quote):
    return {
        "summary": "اختبار",
        "key_points": [],
        "decisions": [],
        "action_items": [
            {
                "task": task,
                "owner": None,
                "deadline": "يوم الخميس",
                "evidence_quote": quote,
            }
        ],
        "dates_and_deadlines": [],
        "important_numbers": [],
        "uncertain_items": [],
    }


cases = [
    {
        "name": "Supported task",
        "result": make_result(
            "إرسال التقرير",
            "ابعتلي التقرير يوم الخميس.",
        ),
    },
    {
        "name": "Unsupported task",
        "result": make_result(
            "حذف التقرير نهائيًا",
            "ابعتلي التقرير يوم الخميس.",
        ),
    },
    {
        "name": "Missing task",
        "result": make_result(
            "",
            "ابعتلي التقرير يوم الخميس.",
        ),
    },
]


for case in cases:
    report = validate_summary(case["result"], transcript)

    print("\n" + "=" * 45)
    print(case["name"])

    for check in report["checks"]:
        if check["field"] == "task":
            print(check["status"], "|", check["reason"])
