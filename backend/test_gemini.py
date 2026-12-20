from ai_service import analyze_inquiry

result = analyze_inquiry(
    "Rahul Sharma",
    "I purchased your premium software plan, "
    "but my payment was deducted and my account "
    "is still not activated. Please resolve this urgently."
)

print("\n========== GEMINI TEST RESULT ==========")

print("Category:", result["category"])
print("Urgency:", result["urgency"])
print("Summary:", result["summary"])
print("Suggested Reply:", result["suggested_reply"])

print("========================================")