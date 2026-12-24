# STUDYVERSE AI — Database Relationship Diagram (Conceptual ERD)

**Version:** 1.0-spec (Part 30) · **Last Updated:** 2026-12-22  
**Note:** High-level conceptual relationships across the 26 consolidated Django apps. No SQL or Django code generated yet.

```mermaid
erDiagram
    USER ||--o{ USER_ROLE : has
    USER ||--o| STUDENT_PROFILE : owns
    USER ||--o| TEACHER_PROFILE : owns
    USER ||--o| PARENT_PROFILE : owns
    USER ||--o{ DEVICE_REGISTRY : registers
    USER ||--o{ CONSENT_RECORD : grants
    USER ||--o{ AUDIT_LOG : generates

    PARENT_PROFILE ||--o{ PARENT_STUDENT_LINK : requests
    STUDENT_PROFILE ||--o{ PARENT_STUDENT_LINK : approves

    EXAM_CATEGORY ||--o{ EXAM : groups
    EXAM ||--o{ EXAM_CONFIG_VERSION : versions
    EXAM_CONFIG_VERSION ||--o{ SUBJECT : contains
    SUBJECT ||--o{ CHAPTER : contains
    CHAPTER ||--o{ TOPIC : contains

    TOPIC ||--o{ QUESTION : classifies
    QUESTION ||--o{ QUESTION_VERSION : versions
    QUESTION ||--o{ LOCALIZED_CONTENT : translates
    QUESTION_COLLECTION ||--o{ QUESTION : aggregates

    STUDENT_PROFILE ||--o{ TEST_ATTEMPT : takes
    MOCK_TEST_VERSION ||--o{ TEST_ATTEMPT : defines
    TEST_ATTEMPT ||--o{ ATTEMPT_RESPONSE : records

    STUDENT_PROFILE ||--o{ AI_CONVERSATION : starts
    AI_CONVERSATION ||--o{ AI_MESSAGE : contains
    AI_MESSAGE }o--o{ STORED_FILE : attaches

    STUDENT_PROFILE ||--o{ HANDWRITTEN_SUBMISSION : uploads
    HANDWRITTEN_SUBMISSION ||--o| OCR_PROCESSING_JOB : processes
    HANDWRITTEN_SUBMISSION ||--o{ RUBRIC_EVALUATION : receives

    STUDENT_PROFILE ||--o{ TOPIC_MASTERY_SNAPSHOT : tracks
    STUDENT_PROFILE ||--o{ STUDY_PLAN : follows
    STUDY_PLAN ||--o{ STUDY_TASK : schedules
    STUDENT_PROFILE ||--o{ STUDENT_LEARNING_PROFILE : configures
    STUDENT_LEARNING_PROFILE ||--o{ RECOMMENDATION : generates

    USER ||--o{ SUBSCRIPTION : holds
    SUBSCRIPTION ||--o{ PAYMENT_ORDER : billed_by
    PAYMENT_ORDER ||--o{ PAYMENT_TRANSACTION : settled_by
    PAYMENT_ORDER ||--o| INVOICE : issues
    USER ||--o{ REWARD_LEDGER : records

    USER ||--o{ NOTIFICATION : receives
    USER ||--o{ SUPPORT_TICKET : opens
    USER ||--o{ MODERATION_REPORT : files
    USER ||--o{ SYNC_QUEUE_ENTRY : queues
```
