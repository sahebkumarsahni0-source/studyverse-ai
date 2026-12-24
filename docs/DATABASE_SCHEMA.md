# STUDYVERSE AI — Database Schema Design

**Version:** 0.1 (Part 3 — Accounts, RBAC & Auth Entities)  
**Last Updated:** 2026-12-22  
**Status:** Design draft only — no migrations created yet.  
**Target Engine:** PostgreSQL (UTF-8 / Unicode enforced end-to-end).

---

## Core Account & Authentication Entities (14 Tables)

1. **`users`** (`User`)
   - `id` (UUID PK), `email` (UNIQUE nullable), `phone_number` (UNIQUE nullable), `password` (Django hash, nullable for OAuth-only), `full_name`, `preferred_language` (`hi`/`en`/`hinglish`), `date_of_birth` (nullable), `country`, `state`, `profile_photo_url` (nullable), `is_email_verified`, `is_phone_verified`, `google_sub` (UNIQUE nullable), `account_status` (enum: `PENDING_VERIFICATION`, `ACTIVE`, `TEMPORARILY_LOCKED`, `SUSPENDED`, `DISABLED`, `DELETION_REQUESTED`, `DELETED_OR_ANONYMISED`), `onboarding_completed`, `created_at`, `updated_at`, `last_login_at`.
   - Indexes: `email`, `phone_number`, `account_status`, `google_sub`.

2. **`student_profiles`** (`StudentProfile`)
   - `id` (UUID PK), `user_id` (1:1 FK → `users`), `display_name` (nullable), `education_level` (nullable), `profile_completion_percent`, `active_exam_profile_id` (nullable FK), `created_at`, `updated_at`.
   - Note: Separate `student_exam_profiles` table (from Part 2) will attach multiple isolated exam profiles to `student_profiles`.

3. **`parent_profiles`** (`ParentProfile`)
   - `id` (UUID PK), `user_id` (1:1 FK → `users`), `preferred_language`, `created_at`, `updated_at`.

4. **`teacher_profiles`** (`TeacherProfile`)
   - `id` (UUID PK), `user_id` (1:1 FK → `users`), `qualifications` (text), `assigned_subjects_json` / M2M join, `verification_status`, `created_at`, `updated_at`.

5. **`roles`** (`Role`)
   - `id` (UUID PK), `code` (UNIQUE: `student`, `parent`, `teacher`, `subject_expert`, `content_manager`, `support_admin`, `finance_admin`, `ai_manager`, `super_admin`), `name`, `description`.

6. **`permissions`** (`Permission`)
   - `id` (UUID PK), `code` (UNIQUE, e.g. `exam.publish`, `question.verify`, `finance.refund`), `module`, `description`.

7. **`user_roles`** (`UserRole`)
   - `id` (UUID PK), `user_id` (FK → `users`), `role_id` (FK → `roles`), `assigned_by_id` (nullable FK → `users`), `assigned_at`, `is_active`.
   - Unique constraint: `(user_id, role_id)`.

8. **`parent_student_connections`** (`ParentStudentConnection`)
   - `id` (UUID PK), `parent_id` (FK → `parent_profiles`), `student_id` (FK → `student_profiles`), `initiated_by` (`student`/`parent`), `invite_token_hash`, `status` (`PENDING`, `APPROVED`, `REJECTED`, `REVOKED`), `approved_at`, `revoked_at`, `created_at`.
   - Index: `(parent_id, student_id, status)`.

9. **`otp_verifications`** (`OTPVerification`)
   - `id` (UUID PK), `user_id` (nullable FK → `users`), `phone_number`, `purpose` (`register`, `login`, `verify_phone`), `otp_hash` (never plaintext), `attempts`, `max_attempts`, `expires_at`, `verified_at` (nullable), `is_used`, `created_at`.
   - Index: `(phone_number, purpose, is_used, expires_at)`.

10. **`email_verifications`** (`EmailVerification`)
    - `id` (UUID PK), `user_id` (FK → `users`), `email`, `token_hash` (never raw token), `expires_at`, `verified_at` (nullable), `is_used`, `created_at`.
    - Index: `(token_hash, is_used, expires_at)`.

11. **`login_sessions`** (`LoginSession`)
    - `id` (UUID PK), `user_id` (FK → `users`), `refresh_token_jti_hash` (UNIQUE), `device_label` (minimal user-agent summary), `ip_prefix` / security metadata (minimised), `is_active`, `last_active_at`, `expires_at`, `revoked_at` (nullable), `created_at`.
    - Index: `(user_id, is_active)`.

12. **`password_resets`** (`PasswordReset`)
    - `id` (UUID PK), `user_id` (FK → `users`), `token_hash`, `expires_at`, `used_at` (nullable), `is_used`, `created_at`.

13. **`account_deletion_requests`** (`AccountDeletionRequest`)
    - `id` (UUID PK), `user_id` (FK → `users`), `reason` (optional), `status` (`PENDING_COOLING_OFF`, `CANCELLED`, `COMPLETED`), `requested_at`, `scheduled_for`, `completed_at` (nullable).

14. **`security_audit_logs`** (`SecurityAuditLog`)
    - `id` (UUID PK), `actor_user_id` (nullable FK → `users`), `target_user_id` (nullable FK → `users`), `event_type` (e.g. `LOGIN_FAILED`, `PASSWORD_CHANGED`, `ROLE_ASSIGNED`, `PARENT_APPROVED`, `ACCOUNT_SUSPENDED`), `metadata_json` (sanitised — never passwords/OTPs/tokens), `created_at`.
    - Index: `(actor_user_id, created_at)`, `(event_type, created_at)`.

---

*Note:* `role_permissions` M2M join table links `roles` ↔ `permissions`. Examination Catalogue, Syllabus Versioning, and Multi-Exam Profile tables from Part 2 will be added during architecture finalisation.


---

## AI Teacher Entities (Part 5 — 12 Tables)

15. **`ai_conversations`** (`AIConversation`) — `id` (UUID PK), `user_id` (FK → `users`), `exam_profile_id` (nullable FK), `title`, `language`, `teaching_mode`, `difficulty_level`, `context_json` (exam/class/board/subject/chapter/topic), `is_archived`, `created_at`, `updated_at`. Index: `(user_id, updated_at)`.
16. **`ai_messages`** (`AIMessage`) — `id` (UUID PK), `conversation_id` (FK → `ai_conversations`), `role` (`user`/`assistant`/`system_event`), `content`, `language`, `teaching_mode`, `is_verified_grounded`, `citations_json` (nullable, real retrieved refs only), `status` (`streaming`/`completed`/`stopped`/`failed`), `created_at`. Index: `(conversation_id, created_at)`.
17. **`ai_message_attachments`** (`AIMessageAttachment`) — `id` (UUID PK), `message_id` (FK → `ai_messages`), `owner_user_id` (FK → `users`), `attachment_type` (`image`/`pdf`/`audio`), `storage_key` (private object path, metadata separated from file bytes), `mime_type`, `file_size_bytes`, `page_count` (nullable), `extracted_text` (nullable), `ocr_confidence` (nullable), `requires_user_confirmation`, `processing_status`, `created_at`.
18. **`ai_providers`** (`AIProvider`) — `id` (UUID PK), `code` (UNIQUE), `name`, `provider_type` (`llm`/`ocr`/`stt`/`tts`/`embedding`), `is_enabled`, `config_json` (non-secret settings; API keys kept in env/secrets manager only), `created_at`, `updated_at`.
19. **`ai_model_configurations`** (`AIModelConfiguration`) — `id` (UUID PK), `provider_id` (FK → `ai_providers`), `model_name`, `capability_type`, `input_cost_per_1k`, `output_cost_per_1k`, `max_tokens`, `timeout_seconds`, `is_default`, `is_active`, `created_at`.
20. **`ai_usage_logs`** (`AIUsageLog`) — `id` (UUID PK), `user_id` (FK → `users`), `provider_id` (FK), `model_id` (FK), `request_type`, `input_tokens`, `output_tokens`, `estimated_cost`, `status`, `duration_ms`, `created_at`. Index: `(user_id, created_at)`.
21. **`ai_feedback`** (`AIFeedback`) — `id` (UUID PK), `conversation_id` (FK), `message_id` (FK), `user_id` (FK), `feedback_type` (`helpful`/`not_helpful`/`incorrect_answer`/`inappropriate`), `comment` (nullable), `review_status` (`pending`/`reviewed`/`resolved`), `reviewed_by_id` (nullable FK), `created_at`.
22. **`ai_error_logs`** (`AIErrorLog`) — `id` (UUID PK), `user_id` (nullable FK), `provider_id` (nullable FK), `error_code`, `sanitised_message`, `request_type`, `created_at`.
23. **`ai_knowledge_sources`** (`AIKnowledgeSource`) — `id` (UUID PK), `title`, `source_type` (`official_syllabus`/`textbook`/`licensed`/`teacher_notes`/`verified_qbank`), `official_reference`, `verification_status` (`draft`/`verified`/`rejected`/`archived`), `is_active`.
24. **`ai_knowledge_documents`** (`AIKnowledgeDocument`) — `id` (UUID PK), `source_id` (FK → `ai_knowledge_sources`), `exam_id` (nullable FK), `exam_version_id` (nullable FK), `subject_id` (nullable FK), `chapter_id` (nullable FK), `topic_id` (nullable FK), `language`, `storage_key`, `verification_status`, `is_published`, `created_at`.
25. **`ai_knowledge_chunks`** (`AIKnowledgeChunk`) — `id` (UUID PK), `document_id` (FK → `ai_knowledge_documents`), `chunk_index`, `content`, `embedding` (vector column — e.g., `pgvector` when selected), `metadata_json`, `is_active`. Index on `document_id` + vector index.
26. **`ai_processing_jobs`** (`AIProcessingJob`) — `id` (UUID PK), `user_id` (nullable FK), `job_type` (`ocr`/`pdf_extract`/`embed_document`/`tts`), `target_ref_id`, `status` (`queued`/`processing`/`completed`/`failed`), `error_message` (nullable), `started_at`, `completed_at`, `created_at`.


---

## Question Bank & PYQ Entities (Part 6 — 18 Tables)

27. **`question_types`** (`QuestionType`) — `id` (UUID PK), `code` (UNIQUE across 15 types), `name`, `validation_schema_json`.
28. **`question_categories`** (`QuestionCategory`) — `id` (UUID PK), `code` (`pyq`/`teacher_verified`/`ai_generated`), `label`, `badge_text`.
29. **`question_sources`** (`QuestionSource`) — `id` (UUID PK), `name`, `url` (nullable), `publisher_or_authority`, `publication_date`, `exam_year`, `attribution_text`, `is_verified`.
30. **`question_source_permissions`** (`QuestionSourcePermission`) — `id` (UUID PK), `source_id` (FK → `question_sources`), `license_status`, `attribution_required`, `reviewer_id` (FK → `users`), `verified_at`, `notes`.
31. **`questions`** (`Question`) — `id` (UUID PK), `category_id` (FK), `type_id` (FK), `source_id` (nullable FK), `exam_id` (nullable FK), `exam_version_id` (nullable FK), `exam_year` (nullable), `paper_name` (nullable), `shift` (nullable), `stage` (nullable), `question_number` (nullable), `language`, `difficulty` (`easy`/`medium`/`hard`/`advanced`), `stem_text`, `media_url` (nullable), `metadata_incomplete`, `origin_type` (`pyq`/`teacher`/`ai`), `status` (`draft`/`ai_checked`/`pending_expert_review`/`verified`/`published`/`rejected`/`archived`/`under_correction`), `created_by_id` (nullable FK), `published_at` (nullable), `created_at`, `updated_at`. Indexes: `(exam_id, exam_year, status)`, `(category_id, difficulty, language, status)`.
32. **`question_options`** (`QuestionOption`) — `id` (UUID PK), `question_id` (FK), `label`, `option_text`, `media_url` (nullable), `order_index`, `is_correct`.
33. **`question_answers`** (`QuestionAnswer`) — `id` (UUID PK), `question_id` (1:1 FK), `answer_payload_json` (supports single/multi/match/numerical tolerance/units/descriptive rubric), `is_verified_key`.
34. **`question_explanations`** (`QuestionExplanation`) — `id` (UUID PK), `question_id` (FK), `language`, `explanation_type` (`official_source`/`teacher_verified`/`ai_generated`), `content`, `reviewer_id` (nullable FK), `is_published`.
35. **`question_topic_mappings`** (`QuestionTopicMapping`) — `id` (UUID PK), `question_id` (FK), `exam_version_id` (FK), `subject_id` (FK), `chapter_id` (nullable FK), `topic_id` (nullable FK), `subtopic_id` (nullable FK), `is_primary`.
36. **`question_reviews`** (`QuestionReview`) — `id` (UUID PK), `question_id` (FK), `reviewer_id` (FK), `decision` (`approve`/`reject`/`request_correction`), `checklist_json`, `notes`, `created_at`.
37. **`question_versions`** (`QuestionVersion`) — `id` (UUID PK), `question_id` (FK), `version_number`, `snapshot_json`, `changed_by_id` (FK), `change_reason`, `created_at`.
38. **`question_reports`** (`QuestionReport`) — `id` (UUID PK), `question_id` (FK), `user_id` (FK), `category`, `description`, `status` (`open`/`under_review`/`resolved`/`dismissed`), `resolved_by_id` (nullable FK), `created_at`.
39. **`question_attempts`** (`QuestionAttempt`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (nullable FK), `question_id` (FK), `submitted_answer_json`, `is_correct` (nullable for descriptive/unverified), `time_spent_seconds`, `created_at`. Index: `(user_id, question_id, created_at)`.
40. **`question_bookmarks`** (`QuestionBookmark`) — `id` (UUID PK), `user_id` (FK), `question_id` (FK), `created_at`. Unique: `(user_id, question_id)`.
41. **`question_notes`** (`QuestionNote`) — `id` (UUID PK), `user_id` (FK), `question_id` (FK), `note_text`, `updated_at`. Unique: `(user_id, question_id)`.
42. **`question_import_jobs`** (`QuestionImportJob`) — `id` (UUID PK), `uploaded_by_id` (FK), `file_format` (`csv`/`xlsx`/`json`), `storage_key`, `status`, `total_rows`, `valid_rows`, `error_rows`, `duplicate_rows`, `error_report_json`, `created_at`, `completed_at`.
43. **`question_collections`** (`QuestionCollection`) — `id` (UUID PK), `title`, `collection_type`, `exam_id` (nullable FK), `description`, `is_teacher_verified`, `is_published`, `created_at`.
44. **`question_collection_items`** (`QuestionCollectionItem`) — `id` (UUID PK), `collection_id` (FK), `question_id` (FK), `order_index`. Unique: `(collection_id, question_id)`.


---

## Exam Intelligence & Topic Priority Entities (Part 7 — 15 Tables)

45. **`analysis_versions`** (`AnalysisVersion`) — `id` (UUID PK), `exam_id` (FK), `exam_version_id` (FK), `version_number`, `status` (`building`/`active`/`archived`/`failed`), `published_at`, `created_at`.
46. **`analysis_data_sources`** (`AnalysisDataSource`) — `id` (UUID PK), `analysis_version_id` (FK), `source_type`, `source_ref_id`, `coverage_notes`.
47. **`exam_paper_coverage`** (`ExamPaperCoverage`) — `id` (UUID PK), `exam_id` (FK), `exam_version_id` (FK), `exam_year`, `paper_name`, `shift`, `total_expected_questions` (nullable), `verified_questions_count`, `mapped_questions_count`, `is_complete`.
48. **`exam_paper_analyses`** (`ExamPaperAnalysis`) — `id` (UUID PK), `analysis_version_id` (FK), `exam_id` (FK), `exam_year`, `papers_analysed_count`, `mapped_questions_count`, `subject_distribution_json`, `difficulty_distribution_json`, `confidence_level`.
49. **`exam_pattern_analyses`** (`ExamPatternAnalysis`) — `id` (UUID PK), `analysis_version_id` (FK), `exam_id` (FK), `pattern_source` (`official`/`inferred_historical`), `total_questions`, `section_distribution_json`, `marks_distribution_json`, `negative_marking_json`, `time_allocation_json`.
50. **`topic_frequencies`** (`TopicFrequency`) — `id` (UUID PK), `analysis_version_id` (FK), `subject_id` (FK), `chapter_id` (nullable FK), `topic_id` (FK), `total_mapped_questions`, `papers_count`, `years_count`, `freq_per_paper`, `freq_per_year`, `recent_freq`, `long_term_freq`, `evidence_status`.
51. **`topic_trends`** (`TopicTrend`) — `id` (UUID PK), `analysis_version_id` (FK), `topic_id` (FK), `year_range_start`, `year_range_end`, `trend_direction` (`rising`/`stable`/`falling`/`newly_introduced`/`insufficient_data`), `series_json`.
52. **`topic_priority_methodologies`** (`TopicPriorityMethodology`) — `id` (UUID PK), `version_code` (UNIQUE), `weights_json`, `thresholds_json`, `description`, `configured_by_id` (FK), `is_active`, `created_at`.
53. **`topic_priority_scores`** (`TopicPriorityScore`) — `id` (UUID PK), `analysis_version_id` (FK), `methodology_id` (FK), `topic_id` (FK), `exam_priority_score`, `priority_label`, `reason_text`, `confidence_level`, `created_at`.
54. **`student_topic_performances`** (`StudentTopicPerformance`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (FK), `topic_id` (FK), `attempted_count`, `correct_count`, `incorrect_count`, `repeated_mistakes_count`, `avg_time_seconds`, `last_practiced_at`, `updated_at`. Unique: `(user_id, exam_profile_id, topic_id)`.
55. **`student_topic_priorities`** (`StudentTopicPriority`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (FK), `topic_id` (FK), `methodology_id` (FK), `personal_priority_score`, `personal_priority_label`, `reason_text`, `recommended_action`, `updated_at`.
56. **`important_question_collections`** (`ImportantQuestionCollection`) — *(to consolidate with Part 6 `QuestionCollection` during final schema approval)*.
57. **`important_question_collection_items`** (`ImportantQuestionCollectionItem`) — *(to consolidate with Part 6 `QuestionCollectionItem` during final schema approval)*.
58. **`analysis_jobs`** (`AnalysisJob`) — `id` (UUID PK), `exam_id` (FK), `exam_version_id` (FK), `trigger_type` (`scheduled`/`manual`/`content_update`), `status`, `error_message` (nullable), `started_at`, `completed_at`, `created_at`.
59. **`analysis_reports`** (`AnalysisReport`) — `id` (UUID PK), `analysis_version_id` (FK), `reported_by_id` (FK), `description`, `status` (`open`/`under_review`/`resolved`), `created_at`.


---

## Mock Test & Exam Simulator Entities (Part 8 — 17 Tables)

60. **`mock_tests`** (`MockTest`) — `id` (UUID PK), `exam_id` (FK), `category` (enum across 8 categories), `title`, `language`, `difficulty`, `status` (`draft`/`ai_checked`/`pending_review`/`expert_verified`/`approved`/`published`/`paused`/`archived`), `attempt_limit` (nullable), `created_by_id` (FK), `created_at`, `updated_at`.
61. **`mock_test_versions`** (`MockTestVersion`) — `id` (UUID PK), `mock_test_id` (FK), `version_number`, `duration_seconds`, `total_questions`, `total_marks` (Decimal), `randomization_config_json`, `is_active`, `created_at`.
62. **`mock_test_sections`** (`MockTestSection`) — `id` (UUID PK), `test_version_id` (FK), `title`, `order_index`, `question_count`, `max_marks` (Decimal), `duration_seconds` (nullable), `navigation_rule` (`free`/`sequential`/`locked`), `scoring_rule_id` (FK).
63. **`mock_test_questions`** (`MockTestQuestion`) — `id` (UUID PK), `test_version_id` (FK), `section_id` (FK), `question_id` (FK), `question_version_id` (nullable FK), `order_index`, `marks_override` (Decimal nullable), `negative_override` (Decimal nullable).
64. **`mock_test_instructions`** (`MockTestInstruction`) — `id` (UUID PK), `test_version_id` (FK), `language`, `content_markdown`, `special_rules_json`.
65. **`test_scoring_rules`** (`TestScoringRule`) — `id` (UUID PK), `name`, `correct_marks` (Decimal), `incorrect_penalty` (Decimal), `unanswered_marks` (Decimal), `allow_negative_total`, `partial_marking_json`, `numerical_tolerance_override` (nullable).
66. **`mock_test_attempts`** (`MockTestAttempt`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (FK), `test_version_id` (FK), `attempt_number`, `status` (`in_progress`/`submitted`/`auto_submitted`/`expired`/`invalidated`), `started_at`, `expires_at`, `submitted_at` (nullable), `snapshot_json` (immutable order/options/scoring), `created_at`. Index: `(user_id, test_version_id, status)`.
67. **`test_attempt_sections`** (`TestAttemptSection`) — `id` (UUID PK), `attempt_id` (FK), `section_id` (FK), `started_at`, `expires_at` (nullable), `completed_at` (nullable), `status`.
68. **`student_responses`** (`StudentResponse`) — `id` (UUID PK), `attempt_id` (FK), `mock_test_question_id` (FK), `status` (`not_visited`/`not_answered`/`answered`/`marked_for_review`/`answered_and_marked`), `response_payload_json`, `time_spent_seconds`, `version_seq` (idempotency), `saved_at`. Unique: `(attempt_id, mock_test_question_id)`.
69. **`student_response_history`** (`StudentResponseHistory`) — `id` (UUID PK), `response_id` (FK), `previous_payload_json`, `new_payload_json`, `changed_at`.
70. **`test_results`** (`TestResult`) — `id` (UUID PK), `attempt_id` (1:1 FK), `total_questions`, `attempted_count`, `correct_count`, `incorrect_count`, `unanswered_count`, `accuracy_percent` (Decimal), `total_marks` (Decimal), `marks_obtained` (Decimal), `time_taken_seconds`, `rank` (nullable), `percentile` (Decimal nullable), `cohort_size` (nullable), `is_provisional`, `computed_at`.
71. **`test_section_results`** (`TestSectionResult`) — `id` (UUID PK), `result_id` (FK), `section_id` (FK), `correct_count`, `incorrect_count`, `unanswered_count`, `marks_obtained` (Decimal), `accuracy_percent` (Decimal), `time_taken_seconds`.
72. **`test_topic_results`** (`TestTopicResult`) — `id` (UUID PK), `result_id` (FK), `topic_id` (FK), `correct_count`, `incorrect_count`, `unanswered_count`, `accuracy_percent` (Decimal), `time_taken_seconds`.
73. **`test_attempt_events`** (`TestAttemptEvent`) — `id` (UUID PK), `attempt_id` (FK), `event_type` (`started`/`section_switch`/`manual_submit`/`auto_submit`/`disconnect`/`reconnect`/`key_correction`), `metadata_json`, `created_at`.
74. **`test_bookmarks`** (`TestBookmark`) — `id` (UUID PK), `user_id` (FK), `mock_test_id` (FK), `created_at`. Unique: `(user_id, mock_test_id)`.
75. **`test_reports`** (`TestReport`) — `id` (UUID PK), `mock_test_id` (FK), `user_id` (FK), `issue_type`, `description`, `status`, `created_at`.
76. **`test_publication_schedules`** (`TestPublicationSchedule`) — `id` (UUID PK), `test_version_id` (FK), `publish_at`, `unpublish_at` (nullable), `status`, `created_by_id` (FK).


---

## AI Answer Checker & Handwritten Evaluation Entities (Part 9 — 18 Tables)

77. **`answer_evaluations`** (`AnswerEvaluation`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (nullable FK), `mock_test_attempt_id` (nullable FK), `evaluation_mode`, `status` (13 states), `language`, `max_marks` (Decimal), `estimated_marks` (Decimal nullable), `is_official_rubric`, `created_at`, `updated_at`.
78. **`answer_submissions`** (`AnswerSubmission`) — `id` (UUID PK), `evaluation_id` (FK), `submission_type` (`handwritten_image`/`typed`/`pdf`/`qa_pair`), `typed_content` (nullable), `question_text` (nullable), `question_id` (nullable FK → `questions`), `created_at`.
79. **`answer_submission_pages`** (`AnswerSubmissionPage`) — `id` (UUID PK), `submission_id` (FK), `page_number`, `storage_key` (private), `rotation_deg`, `is_blank`, `is_duplicate`, `quality_flag`.
80. **`answer_attachments`** (`AnswerAttachment`) — `id` (UUID PK), `owner_user_id` (FK), `submission_id` (FK), `storage_key`, `mime_type`, `file_size_bytes`, `page_count` (nullable), `checksum`, `created_at`.
81. **`ocr_processing_jobs`** (`OCRProcessingJob`) — `id` (UUID PK), `submission_id` (FK), `provider_id` (FK), `status`, `error_message` (nullable), `duration_ms`, `created_at`, `completed_at`.
82. **`extracted_answer_texts`** (`ExtractedAnswerText`) — `id` (UUID PK), `page_id` (FK), `raw_text`, `confirmed_text` (nullable), `uncertain_spans_json`, `confidence_flag`, `confirmed_by_user_at` (nullable).
83. **`question_answer_mappings`** (`QuestionAnswerMapping`) — `id` (UUID PK), `evaluation_id` (FK), `question_id` (nullable FK), `extracted_question_ref`, `page_refs_json`, `match_method`, `is_user_confirmed`.
84. **`evaluation_rubrics`** (`EvaluationRubric`) — `id` (UUID PK), `name`, `exam_id` (nullable FK), `subject_id` (nullable FK), `question_type`, `is_official_scheme`, `is_active`, `created_by_id` (FK).
85. **`evaluation_rubric_versions`** (`EvaluationRubricVersion`) — `id` (UUID PK), `rubric_id` (FK), `version_number`, `max_marks` (Decimal), `notes`, `approved_by_id` (nullable FK), `created_at`.
86. **`rubric_criteria`** (`RubricCriterion`) — `id` (UUID PK), `rubric_version_id` (FK), `label`, `description`, `max_marks` (Decimal), `order_index`.
87. **`evaluation_results`** (`EvaluationResult`) — `id` (UUID PK), `evaluation_id` (FK), `rubric_version_id` (nullable FK), `estimated_marks` (Decimal nullable), `max_marks` (Decimal), `result_origin` (`ai_estimate`/`human_reviewed`), `dimension_scores_json`, `disclaimer_text`, `created_at`.
88. **`evaluation_criterion_results`** (`EvaluationCriterionResult`) — `id` (UUID PK), `result_id` (FK), `criterion_id` (FK), `marks_awarded` (Decimal), `max_marks` (Decimal), `feedback_text`.
89. **`evaluation_feedbacks`** (`EvaluationFeedback`) — `id` (UUID PK), `result_id` (FK), `missing_points_json`, `incorrect_points_json`, `detected_mistakes_json`, `summary_text`, `language`.
90. **`improved_answers`** (`ImprovedAnswer`) — `id` (UUID PK), `evaluation_id` (FK), `style` (`simple`/`short_exam`/`detailed_exam`/`point_wise`/`beginner`), `content`, `keywords_json`, `is_ai_suggested` (always true).
91. **`evaluation_confidence_records`** (`EvaluationConfidenceRecord`) — `id` (UUID PK), `evaluation_id` (FK), `confidence_level` (`normal`/`low`/`unreliable`), `reasons_json`, `requires_confirmation`.
92. **`evaluation_reports`** (`EvaluationReport`) — `id` (UUID PK), `evaluation_id` (FK), `user_id` (FK), `reason`, `status`, `created_at`.
93. **`human_reviews`** (`HumanReview`) — `id` (UUID PK), `evaluation_id` (FK), `original_result_id` (FK), `reviewer_id` (FK), `revised_marks` (Decimal nullable), `comments`, `change_reason`, `created_at`.
94. **`evaluation_usage_logs`** (`EvaluationUsageLog`) — `id` (UUID PK), `user_id` (FK), `evaluation_id` (FK), `provider_id` (FK), `pages_processed`, `images_processed`, `tokens_used`, `estimated_cost`, `status`, `created_at`.


---

## Study Planner, Revision & Spaced Repetition Entities (Part 10 — 21 Tables)

95. **`study_plans`** (`StudyPlan`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (nullable FK for combined plans), `title`, `target_exam_date` (nullable), `status` (`active`/`paused`/`completed`/`archived`), `active_version_id` (nullable FK), `created_at`, `updated_at`.
96. **`study_plan_versions`** (`StudyPlanVersion`) — `id` (UUID PK), `plan_id` (FK), `version_number`, `origin` (`manual`/`ai_generated`/`adaptive_replan`), `summary_json`, `created_at`.
97. **`study_availability`** (`StudyAvailability`) — `id` (UUID PK), `user_id` (FK), `day_of_week`, `slot_type` (`available`/`sleep`/`school`/`coaching`/`work`/`meal`/`personal`/`holiday`), `start_time`, `end_time`.
98. **`study_goals`** (`StudyGoal`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (nullable FK), `period_type` (`daily`/`weekly`/`monthly`), `target_minutes`, `target_tasks`, `start_date`, `end_date`.
99. **`study_schedules`** (`StudySchedule`) — `id` (UUID PK), `plan_version_id` (FK), `schedule_date`, `planned_minutes`, `is_rest_day`.
100. **`study_tasks`** (`StudyTask`) — `id` (UUID PK), `plan_id` (FK), `schedule_id` (nullable FK), `user_id` (FK), `exam_profile_id` (nullable FK), `subject_id` (nullable FK), `chapter_id` (nullable FK), `topic_id` (nullable FK), `task_type` (14 types), `linked_ref_type`, `linked_ref_id`, `start_time`, `end_time`, `estimated_minutes`, `priority` (`high`/`medium`/`normal`), `priority_reason`, `is_manual_edit`, `status` (`pending`/`in_progress`/`completed`/`missed`/`skipped`/`backlog`), `completed_at`. Index: `(user_id, schedule_id, status)`.
101. **`study_task_dependencies`** (`StudyTaskDependency`) — `id` (UUID PK), `task_id` (FK), `depends_on_task_id` (FK).
102. **`study_sessions`** (`StudySession`) — `id` (UUID PK), `user_id` (FK), `task_id` (nullable FK), `subject_id` (nullable FK), `chapter_id` (nullable FK), `topic_id` (nullable FK), `started_at`, `ended_at` (nullable), `active_duration_seconds`, `paused_duration_seconds`, `status` (`active`/`paused`/`completed`/`cancelled`), `reflection_json`.
103. **`study_session_events`** (`StudySessionEvent`) — `id` (UUID PK), `session_id` (FK), `event_type` (`start`/`pause`/`resume`/`complete`/`cancel`), `occurred_at`.
104. **`study_progress`** (`StudyProgress`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (nullable FK), `progress_date`, `planned_minutes`, `actual_active_minutes`, `tasks_completed`, `revisions_completed`, `questions_practiced`, `mocks_attempted`.
105. **`topic_mastery_records`** (`TopicMasteryRecord`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (FK), `topic_id` (FK), `status` (`not_started`/`learning`/`needs_practice`/`needs_revision`/`improving`/`strong`), `evidence_json`, `last_recalled_at`, `updated_at`. Unique: `(user_id, exam_profile_id, topic_id)`.
106. **`revision_schedules`** (`RevisionSchedule`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (FK), `topic_id` (FK), `next_review_date`, `interval_days`, `revision_count`, `algorithm_state_json`, `status`, `updated_at`.
107. **`revision_attempts`** (`RevisionAttempt`) — `id` (UUID PK), `schedule_id` (FK), `user_id` (FK), `recall_outcome` (`easy`/`good`/`hard`/`forgot`), `practice_ref_type`, `practice_ref_id`, `reviewed_at`.
108. **`flashcard_decks`** (`FlashcardDeck`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (nullable FK), `subject_id` (nullable FK), `title`, `language`, `created_at`.
109. **`flashcards`** (`Flashcard`) — `id` (UUID PK), `deck_id` (FK), `front_prompt`, `back_answer`, `explanation`, `topic_id` (nullable FK), `media_url` (nullable), `source_type` (`personal`/`lesson`/`ai_generated`), `difficulty_flag`, `created_at`.
110. **`flashcard_reviews`** (`FlashcardReview`) — `id` (UUID PK), `card_id` (FK), `user_id` (FK), `rating` (`known`/`difficult`/`again`), `next_review_at`, `reviewed_at`.
111. **`study_calendar_events`** (`StudyCalendarEvent`) — `id` (UUID PK), `user_id` (FK), `event_type` (`study`/`revision`/`mock`/`exam_date`/`personal`), `title`, `starts_at`, `ends_at`, `linked_ref_id`.
112. **`study_reminders`** (`StudyReminder`) — `id` (UUID PK), `user_id` (FK), `target_ref_type`, `target_ref_id`, `remind_at`, `channel`, `status` (`pending`/`sent`/`cancelled`).
113. **`study_notification_preferences`** (`StudyNotificationPreference`) — `id` (UUID PK), `user_id` (1:1 FK), `quiet_hours_start`, `quiet_hours_end`, `daily_limit`, `streaks_enabled`, `categories_json`.
114. **`study_plan_changes`** (`StudyPlanChange`) — `id` (UUID PK), `plan_id` (FK), `from_version_id` (FK), `to_version_id` (FK), `change_type` (`manual`/`replan_accepted`/`replan_rejected`), `diff_json`, `created_at`.
115. **`study_plan_recommendations`** (`StudyPlanRecommendation`) — `id` (UUID PK), `user_id` (FK), `plan_id` (nullable FK), `source_module`, `reason_text`, `payload_json`, `status` (`pending`/`accepted`/`dismissed`), `created_at`.


---

## Student Performance Analytics & Insights Entities (Part 11 — 16 Tables)

116. **`student_performance_snapshots`** (`StudentPerformanceSnapshot`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (nullable FK), `period_type`, `period_start`, `period_end`, `metrics_json`, `data_freshness_at`, `created_at`. Index: `(user_id, exam_profile_id, period_start)`.
117. **`subject_performance_summaries`** (`SubjectPerformanceSummary`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (FK), `subject_id` (FK), `attempted_count`, `correct_count`, `incorrect_count`, `unanswered_count`, `accuracy_percent` (Decimal nullable), `avg_time_seconds`, `confidence_level`, `updated_at`. Unique: `(user_id, exam_profile_id, subject_id)`.
118. **`chapter_performance_summaries`** (`ChapterPerformanceSummary`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (FK), `chapter_id` (FK), `attempted_count`, `correct_count`, `incorrect_count`, `accuracy_percent` (Decimal nullable), `learning_status`, `confidence_level`, `updated_at`.
119. **`topic_performance_summaries`** (`TopicPerformanceSummary`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (FK), `topic_id` (FK), `attempted_count`, `correct_count`, `incorrect_count`, `accuracy_percent` (Decimal nullable), `learning_status`, `confidence_level`, `last_studied_at`, `last_revised_at`, `updated_at`. *(Reconcile with Part 7 `StudentTopicPerformance` during final schema consolidation.)*
120. **`performance_metrics`** (`PerformanceMetric`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (nullable FK), `metric_code`, `value_decimal` (Decimal), `sample_size`, `source_module`, `computed_at`.
121. **`performance_trends`** (`PerformanceTrend`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (nullable FK), `metric_code`, `granularity` (`daily`/`weekly`/`monthly`), `series_json` (values + sample counts), `updated_at`.
122. **`student_learning_insights`** (`StudentLearningInsight`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (nullable FK), `title`, `explanation`, `evidence_json`, `period_label`, `confidence_level`, `suggested_action`, `related_topic_id` (nullable FK), `is_ai_generated`, `generated_at`.
123. **`learning_recommendations`** (`LearningRecommendation`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (nullable FK), `recommendation_type`, `reason_text`, `target_ref_type`, `target_ref_id`, `status` (`active`/`saved`/`dismissed`/`completed`), `created_at`, `updated_at`.
124. **`student_readiness_assessments`** (`StudentReadinessAssessment`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (FK), `readiness_score` (Decimal nullable), `readiness_label`, `confidence_level`, `missing_data_notes`, `methodology_version`, `disclaimer_text`, `computed_at`.
125. **`readiness_factors`** (`ReadinessFactor`) — `id` (UUID PK), `assessment_id` (FK), `factor_code`, `factor_score` (Decimal nullable), `weight`, `evidence_summary`.
126. **`performance_goals`** (`PerformanceGoal`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (nullable FK), `goal_type` (`daily`/`weekly`/`monthly`/`exam`), `target_metric`, `target_value` (Decimal), `deadline`, `status`, `created_at`, `updated_at`.
127. **`goal_progress`** (`GoalProgress`) — `id` (UUID PK), `goal_id` (FK), `current_value` (Decimal), `remaining_value` (Decimal), `recorded_at`.
128. **`performance_reports`** (`PerformanceReport`) — `id` (UUID PK), `user_id` (FK), `exam_profile_id` (nullable FK), `report_type`, `period_start`, `period_end`, `storage_key` (private PDF), `limitations_text`, `status`, `created_at`.
129. **`dashboard_preferences`** (`DashboardPreference`) — `id` (UUID PK), `user_id` (1:1 FK), `default_exam_profile_id` (nullable FK), `default_period`, `widgets_config_json`, `chart_preferences_json`, `updated_at`.
130. **`analytics_events`** (`AnalyticsEvent`) — `id` (UUID PK), `user_id` (FK), `event_type`, `source_module`, `source_ref_id`, `payload_json`, `occurred_at`. Index: `(user_id, event_type, occurred_at)`.
131. **`analytics_aggregation_jobs`** (`AnalyticsAggregationJob`) — `id` (UUID PK), `job_type`, `scope_ref_id` (nullable), `status`, `error_message` (nullable), `started_at`, `completed_at`, `created_at`.


---

## Current Affairs, Daily News & GK Entities (Part 13 — 27 Tables)

132. **`news_source_reliabilities`** (`NewsSourceReliability`) — `id`, `code`, `label`, `criteria_description`.
133. **`news_sources`** (`NewsSource`) — `id`, `name`, `url`, `source_type` (`primary_govt`/`international_org`/`licensed_publisher`), `reliability_id` (FK), `license_status`, `is_active`.
134. **`news_categories`** (`NewsCategory`) — `id`, `slug` (UNIQUE across 25+ dynamic categories), `name`, `parent_id` (nullable), `is_active`.
135. **`news_tags`** (`NewsTag`) — `id`, `name`, `slug`.
136. **`news_articles`** (`NewsArticle`) — `id` (UUID PK), `title`, `short_summary`, `detailed_explanation`, `publication_date`, `event_date` (nullable), `source_id` (FK), `original_source_url`, `category_id` (FK), `language`, `relevance_level` (`high`/`medium`/`general`), `editorial_status` (`draft`/`source_checked`/`ai_summary_generated`/`editorial_review`/`verified`/`published`/`needs_correction`/`rejected`/`archived`/`withdrawn`), `last_verified_at`, `review_due_at`, `created_at`, `updated_at`.
137. **`news_article_versions`** (`NewsArticleVersion`) — `id`, `article_id` (FK), `version_number`, `snapshot_json`, `changed_by_id` (FK), `created_at`.
138. **`news_exam_mappings`** (`NewsExamMapping`) — `id`, `article_id` (FK), `exam_id` (FK), `relevance_reason`.
139. **`news_subject_mappings`** (`NewsSubjectMapping`) — `id`, `article_id` (FK), `subject_id` (FK).
140. **`news_summaries`** (`NewsSummary`) — `id`, `article_id` (FK), `language`, `summary_json` (9-part structure), `is_ai_generated`, `reviewed_by_id` (nullable FK).
141. **`news_translations`** (`NewsTranslation`) — `id`, `article_id` (FK), `language`, `title`, `content`, `translation_status`, `reviewer_id` (nullable FK).
142. **`news_facts`** (`NewsFact`) — `id`, `article_id` (FK), `fact_text`, `claim_status` (`verified`/`disputed`/`needs_review`).
143. **`news_fact_sources`** (`NewsFactSource`) — `id`, `fact_id` (FK), `source_id` (FK), `reference_url`, `published_date`.
144. **`news_reviews`** (`NewsReview`) — `id`, `article_id` (FK), `reviewer_id` (FK), `decision`, `comments`, `created_at`.
145. **`news_corrections`** (`NewsCorrection`) — `id`, `article_id` (FK), `from_version_id` (FK), `to_version_id` (FK), `reason`, `notice_text`, `reviewer_id` (FK), `is_significant`, `created_at`.
146. **`news_timeline_events`** (`NewsTimelineEvent`) — `id`, `topic_key`, `article_id` (nullable FK), `event_date`, `title`, `description`, `source_id` (FK).
147. **`current_affairs_quizzes`** (`CurrentAffairsQuiz`) — `id`, `title`, `quiz_type` (12 modes), `date_range_start`, `date_range_end`, `exam_id` (nullable FK), `category_id` (nullable FK), `language`, `is_published`.
148. **`current_affairs_questions`** (`CurrentAffairsQuestion`) — `id`, `quiz_id` (FK), `article_id` (nullable FK), `question_id` (nullable FK → `questions`), `is_ai_generated`, `order_index`.
149. **`current_affairs_attempts`** (`CurrentAffairsAttempt`) — `id`, `user_id` (FK), `quiz_id` (FK), `score` (Decimal), `accuracy_percent` (Decimal nullable), `submitted_at`.
150. **`news_bookmarks`** (`NewsBookmark`) — `id`, `user_id` (FK), `article_id` (FK), `created_at`. Unique: `(user_id, article_id)`.
151. **`news_collections`** (`NewsCollection`) — `id`, `user_id` (FK), `title`, `created_at`.
152. **`news_collection_items`** (`NewsCollectionItem`) — `id`, `collection_id` (FK), `article_id` (FK).
153. **`current_affairs_flashcards`** (`CurrentAffairsFlashcard`) — `id`, `user_id` (FK), `article_id` (FK), `flashcard_id` (FK → `flashcards`).
154. **`news_reading_activities`** (`NewsReadingActivity`) — `id`, `user_id` (FK), `article_id` (FK), `meaningful_read_seconds`, `is_completed_read`, `read_at`.
155. **`news_notification_preferences`** (`NewsNotificationPreference`) — *(consolidate with unified notification preferences before migrations)*.
156. **`news_ingestion_jobs`** (`NewsIngestionJob`) — `id`, `source_id` (FK), `method` (`rss`/`api`/`licensed`/`manual`/`upload`), `status`, `fetched_count`, `duplicate_count`, `error_message` (nullable), `started_at`, `completed_at`.
157. **`news_duplicate_records`** (`NewsDuplicateRecord`) — `id`, `article_id` (FK), `matched_article_id` (FK), `similarity_score`, `resolution_status`.
158. **`news_reports`** (`NewsReport`) — `id`, `article_id` (FK), `user_id` (FK), `reason`, `status`, `created_at`.


---

## Digital Notes & Personal Study Library Entities (Part 14 — 23 Tables)

159. `student_notes` (`StudentNote`) · 160. `note_versions` (`NoteVersion`) · 161. `note_folders` (`NoteFolder`) · 162. `note_folder_items` (`NoteFolderItem`) · 163. `note_tags` (`NoteTag`) · 164. `note_bookmarks` (`NoteBookmark`) · 165. `note_attachments` (`NoteAttachment` — *consolidate w/ shared storage metadata*) · 166. `note_annotations` (`NoteAnnotation`) · 167. `note_shares` (`NoteShare`) · 168. `note_share_permissions` (`NoteSharePermission`) · 169. `formula_entries` (`FormulaEntry`) · 170. `definition_entries` (`DefinitionEntry`) · 171. `vocabulary_entries` (`VocabularyEntry`) · 172. `quick_revision_facts` (`QuickRevisionFact`) · 173. `mind_maps` (`MindMap`) · 174. `mind_map_nodes` (`MindMapNode`) · 175. `mind_map_connections` (`MindMapConnection`) · 176. `document_extraction_jobs` (`DocumentExtractionJob` — *consolidate w/ shared OCR pipeline*) · 177. `ocr_results` (`OCRResult` — *consolidate w/ shared OCR pipeline*) · 178. `note_revision_schedules` (`NoteRevisionSchedule` — *reconcile w/ Part 10 `RevisionSchedule`*) · 179. `note_sync_records` (`NoteSyncRecord`) · 180. `note_export_jobs` (`NoteExportJob`) · 181. `note_access_audits` (`NoteAccessAudit`).
*(All tables use UUID PKs, strict `owner_user_id` scoping, timestamps, composite indexes, and soft-delete/retention metadata matching Parts 3–13.)*


---

## Video Learning, Courses & Live Classes Entities (Part 15 — 28 Tables)

182. `instructor_profiles` (`InstructorProfile`) · 183. `instructor_verifications` (`InstructorVerification`) · 184. `video_courses` (`VideoCourse`) · 185. `course_sections` (`CourseSection`) · 186. `video_lectures` (`VideoLecture`) · 187. `video_assets` (`VideoAsset`) · 188. `video_processing_jobs` (`VideoProcessingJob`) · 189. `video_subtitles` (`VideoSubtitle`) · 190. `video_transcripts` (`VideoTranscript`) · 191. `video_chapters` (`VideoChapter`) · 192. `course_enrollments` (`CourseEnrollment`) · 193. `video_progress` (`VideoProgress`) · 194. `video_bookmarks` (`VideoBookmark`) · 195. `video_notes` (`VideoNote`) · 196. `video_collections` (`VideoCollection`) · 197. `video_collection_items` (`VideoCollectionItem`) · 198. `live_classes` (`LiveClass`) · 199. `live_class_registrations` (`LiveClassRegistration`) · 200. `live_class_attendances` (`LiveClassAttendance`) · 201. `live_class_recordings` (`LiveClassRecording`) · 202. `live_class_interactions` (`LiveClassInteraction`) · 203. `live_class_polls` (`LiveClassPoll`) · 204. `video_quizzes` (`VideoQuiz`) · 205. `video_assignments` (`VideoAssignment`) · 206. `video_reviews` (`VideoReview`) · 207. `video_reports` (`VideoReport`) · 208. `video_licenses` (`VideoLicense`) · 209. `video_publication_histories` (`VideoPublicationHistory`).
*(All tables use UUID PKs, strict RBAC/ownership checks, timestamps, and indexed lookup columns; consolidate `InstructorProfile` with Part 3 `TeacherProfile` and `VideoLicense` with shared licensing records during final schema approval.)*


---

## Community, Doubt Solving & Peer Learning Entities (Part 16 — 28 Tables)

210. `communities` (`Community`) · 211. `community_categories` (`CommunityCategory`) · 212. `community_memberships` (`CommunityMembership`) · 213. `community_posts` (`CommunityPost`) · 214. `community_post_versions` (`CommunityPostVersion`) · 215. `community_comments` (`CommunityComment`) · 216. `community_reactions` (`CommunityReaction`) · 217. `community_bookmarks` (`CommunityBookmark`) · 218. `doubt_questions` (`DoubtQuestion`) · 219. `doubt_attachments` (`DoubtAttachment` — *shared storage*) · 220. `doubt_assignments` (`DoubtAssignment`) · 221. `doubt_responses` (`DoubtResponse`) · 222. `doubt_follow_ups` (`DoubtFollowUp`) · 223. `doubt_status_histories` (`DoubtStatusHistory`) · 224. `accepted_answers` (`AcceptedAnswer`) · 225. `teacher_reviews` (`TeacherReview`) · 226. `study_groups` (`StudyGroup`) · 227. `study_group_memberships` (`StudyGroupMembership`) · 228. `study_group_invitations` (`StudyGroupInvitation`) · 229. `study_group_activities` (`StudyGroupActivity`) · 230. `direct_conversations` (`DirectConversation`) · 231. `direct_messages` (`DirectMessage`) · 232. `user_blocks` (`UserBlock`) · 233. `community_reports` (`CommunityReport`) · 234. `moderation_actions` (`ModerationAction`) · 235. `moderation_appeals` (`ModerationAppeal`) · 236. `community_notifications` (`CommunityNotification` — *shared notifications*) · 237. `user_reputation_records` (`UserReputationRecord`).


---

## Parent Dashboard, Teacher Portal & Assignments (Part 17 — 21 Net-New Tables)
*(Reuses `ParentProfile`, `TeacherProfile`, `ParentStudentConnection` from Part 3 and `TeacherVerification` / `InstructorVerification` from Part 15.)*

238. `parent_permissions` (`ParentPermission`) · 239. `parent_invitations` (`ParentInvitation`) · 240. `teacher_classes` (`TeacherClass`) · 241. `teacher_class_memberships` (`TeacherClassMembership`) · 242. `teacher_student_assignments` (`TeacherStudentAssignment`) · 243. `class_schedules` (`ClassSchedule`) · 244. `assignments` (`Assignment`) · 245. `assignment_questions` (`AssignmentQuestion`) · 246. `assignment_attachments` (`AssignmentAttachment` — *shared storage*) · 247. `assignment_submissions` (`AssignmentSubmission`) · 248. `assignment_submission_files` (`AssignmentSubmissionFile` — *shared storage*) · 249. `assignment_evaluations` (`AssignmentEvaluation`) · 250. `assignment_rubrics` (`AssignmentRubric`) · 251. `assignment_feedbacks` (`AssignmentFeedback`) · 252. `assignment_submission_histories` (`AssignmentSubmissionHistory`) · 253. `teacher_announcements` (`TeacherAnnouncement`) · 254. `parent_teacher_conversations` (`ParentTeacherConversation`) · 255. `parent_teacher_messages` (`ParentTeacherMessage`) · 256. `parent_reports` (`ParentReport` — *consolidate w/ `PerformanceReport`*) · 257. `teacher_activity_logs` (`TeacherActivityLog`) · 258. `student_academic_summaries` (`StudentAcademicSummary` — *derive from analytics summaries*).

---

## Admin Control Center & Platform Operations (Part 18 — 20 Net-New Tables + 10 Reused/Consolidated)
*(Reuses/consolidates: `AIProviderConfig`/`AIModelConfig` → Part 5 `AIProvider`/`AIModelConfiguration`; `ModerationReport`/`ModerationAction`/`ModerationAppeal` → Part 16; `BulkImportJob` → Part 12; `NotificationTemplate`/`Campaign`/`Delivery` → unified notification service across Parts 10/13/16/17.)*

259. `admin_profiles` (`AdminProfile`) · 260. `admin_roles` (`AdminRole`) · 261. `admin_permissions` (`AdminPermission`) · 262. `admin_role_permissions` (`AdminRolePermission`) · 263. `admin_sessions` (`AdminSession`) · 264. `admin_mfa` (`AdminMFA`) · 265. `admin_login_attempts` (`AdminLoginAttempt`) · 266. `admin_audit_logs` (`AdminAuditLog` — *append-only*) · 267. `admin_security_alerts` (`AdminSecurityAlert`) · 268. `platform_settings` (`PlatformSetting`) · 269. `feature_flags` (`FeatureFlag`) · 270. `integration_configs` (`IntegrationConfig` — *no plaintext secrets*) · 271. `ai_prompt_versions` (`AIPromptVersion`) · 272. `ai_usage_records` (`AIUsageRecord`) · 273. `content_reviews` (`ContentReview` — *centralized*) · 274. `support_tickets` (`SupportTicket`) · 275. `support_ticket_messages` (`SupportTicketMessage` — *`is_internal` flag*) · 276. `backup_records` (`BackupRecord`) · 277. `system_health_records` (`SystemHealthRecord`) · 278. `data_requests` (`DataRequest`) · *(plus `BulkExportJob` merged with shared export tracking / Part 12).*

---

## Global Search Engine & Smart Discovery (Part 19 — 10 Net-New Tables)
*(References canonical source tables via `source_module` + `source_content_id`; full details in `SEARCH_DATABASE_DESIGN.md`.)*

279. `search_documents` (`SearchDocument`) · 280. `search_index_records` (`SearchIndexRecord`) · 281. `search_synonyms` (`SearchSynonym`) · 282. `search_query_logs` (`SearchQueryLog`) · 283. `search_click_events` (`SearchClickEvent`) · 284. `recent_searches` (`RecentSearch`) · 285. `saved_searches` (`SavedSearch`) · 286. `search_alerts` (`SearchAlert`) · 287. `search_index_jobs` (`SearchIndexJob`) · 288. `search_configurations` (`SearchConfiguration`).

---

## Centralized Notification & Communication System (Part 20 — 11 Canonical Tables)
*(Consolidates prior scattered models: `StudyNotificationPreference` (Part 10), `NewsNotificationPreference` (Part 13), `CommunityNotification` (Part 16), and Part 18 `Notification*`; details in `NOTIFICATION_DATABASE_DESIGN.md`.)*

289. `notifications` (`Notification`) · 290. `notification_templates` (`NotificationTemplate`) · 291. `notification_preferences` (`NotificationPreference`) · 292. `notification_devices` (`NotificationDevice`) · 293. `notification_providers` (`NotificationProvider`) · 294. `notification_deliveries` (`NotificationDelivery`) · 295. `notification_schedules` (`NotificationSchedule`) · 296. `notification_events` (`NotificationEvent`) · 297. `notification_retries` (`NotificationRetry`) · 298. `notification_campaigns` (`NotificationCampaign`) · 299. `notification_audit_logs` (`NotificationAuditLog`).

---

## Subscriptions, Billing, Payments & Revenue (Part 21 — 17 Planned Tables)
*(Exact `Decimal` / paise precision; details in `PAYMENT_DATABASE_DESIGN.md`. `WalletLedger` conditional on legal/regulatory review.)*

300. `subscription_plans` (`SubscriptionPlan`) · 301. `subscription_features` (`SubscriptionFeature`) · 302. `subscriptions` (`Subscription`) · 303. `subscription_histories` (`SubscriptionHistory`) · 304. `payment_orders` (`PaymentOrder`) · 305. `payment_transactions` (`PaymentTransaction`) · 306. `payment_webhook_events` (`PaymentWebhookEvent`) · 307. `invoices` (`Invoice`) · 308. `refund_requests` (`RefundRequest`) · 309. `refund_transactions` (`RefundTransaction`) · 310. `coupons` (`Coupon`) · 311. `coupon_redemptions` (`CouponRedemption`) · 312. `referrals` (`Referral`) · 313. `referral_rewards` (`ReferralReward`) · 314. `usage_quotas` (`UsageQuota`) · 315. `usage_records` (`UsageRecord`) · 316. `wallet_ledger` (`WalletLedger` — *conditional*).

---

## Cybersecurity, Privacy & Incident Response (Part 22 — 5 Net-New Tables + 8 Consolidated)
*(Reuses/consolidates: `LoginSession` & `DeviceSession` → Part 3 `LoginSession`; `MFAConfiguration` → Part 18 `AdminMFA` / shared MFA; `AuditLog` → `AdminAuditLog`; `SecurityAlert` → `AdminSecurityAlert`; `PrivacyRequest` & `DataDeletionRequest` → Part 18 `DataRequest`; `ConsentRecord` extended across Parts 3/16/17.)*

317. `security_events` (`SecurityEvent`) · 318. `security_incidents` (`SecurityIncident`) · 319. `risk_assessments` (`RiskAssessment`) · 320. `security_configurations` (`SecurityConfiguration`) · 321. `provider_credential_references` (`ProviderCredentialReference` — *refs only, zero plaintext secrets*).

---

## Offline Learning, Sync & Download Manager (Part 23 — 11 Planned Tables)
*(Details in `OFFLINE_LEARNING_SPECIFICATION.md` & `OFFLINE_STORAGE_ARCHITECTURE.md`; reconcile `DeviceRegistration` with Part 20 `NotificationDevice`.)*

322. `offline_content_packages` (`OfflineContentPackage`) · 323. `download_records` (`DownloadRecord`) · 324. `download_queues` (`DownloadQueue`) · 325. `sync_records` (`SyncRecord`) · 326. `sync_queues` (`SyncQueue`) · 327. `sync_conflicts` (`SyncConflict`) · 328. `device_registrations` (`DeviceRegistration`) · 329. `offline_practice_attempts` (`OfflinePracticeAttempt`) · 330. `local_content_versions` (`LocalContentVersion`) · 331. `content_manifests` (`ContentManifest`) · 332. `storage_usage_records` (`StorageUsageRecord`).

---

## Help Center, Customer Support & Feature Requests (Part 24 — 14 Net-New Tables)
*(Reuses Part 18 `SupportTicket` #274 and `SupportTicketMessage` #275; details in `SUPPORT_DATABASE_DESIGN.md`.)*

333. `ticket_attachments` (`TicketAttachment`) · 334. `ticket_assignments` (`TicketAssignment`) · 335. `support_teams` (`SupportTeam`) · 336. `support_agents` (`SupportAgent`) · 337. `ticket_status_histories` (`TicketStatusHistory`) · 338. `ticket_priority_histories` (`TicketPriorityHistory`) · 339. `help_categories` (`HelpCategory`) · 340. `help_articles` (`HelpArticle`) · 341. `help_article_versions` (`HelpArticleVersion`) · 342. `support_conversations` (`SupportConversation`) · 343. `support_feedbacks` (`SupportFeedback`) · 344. `feature_requests` (`FeatureRequest`) · 345. `ticket_slas` (`TicketSLA`) · 346. `support_audit_logs` (`SupportAuditLog`).

---

## AI Content Moderation & Trust and Safety (Part 25 — 11 Net-New Tables)
*(Reuses Part 16/18 `ModerationReport`, `ModerationAction`, `ModerationAppeal` & Part 22 `SecurityIncident`; details in `MODERATION_DATABASE_DESIGN.md`.)*

347. `moderation_rules` (`ModerationRule`) · 348. `moderation_events` (`ModerationEvent`) · 349. `moderation_results` (`ModerationResult`) · 350. `moderation_cases` (`ModerationCase`) · 351. `moderator_assignments` (`ModeratorAssignment`) · 352. `user_warnings` (`UserWarning`) · 353. `account_restrictions` (`AccountRestriction`) · 354. `appeal_decisions` (`AppealDecision`) · 355. `content_evidences` (`ContentEvidence`) · 356. `moderation_audit_logs` (`ModerationAuditLog`) · 357. `copyright_complaints` (`CopyrightComplaint`).

---

## Gamification, Rewards, Referral, Affiliate & Leaderboards (Part 26 — 25 Net-New Tables)
*(Reuses Part 21 `Referral` #312 & `ReferralReward` #313; exact `Decimal`/paise precision on monetary balances.)*

358. `learning_point_rules` (`LearningPointRule`) · 359. `learning_point_transactions` (`LearningPointTransaction`) · 360. `student_levels` (`StudentLevel`) · 361. `student_level_histories` (`StudentLevelHistory`) · 362. `achievements` (`Achievement`) · 363. `student_achievements` (`StudentAchievement`) · 364. `learning_streaks` (`LearningStreak`) · 365. `challenges` (`Challenge`) · 366. `challenge_participations` (`ChallengeParticipation`) · 367. `challenge_progress` (`ChallengeProgress`) · 368. `personalized_missions` (`PersonalizedMission`) · 369. `referral_codes` (`ReferralCode`) · 370. `referral_attributions` (`ReferralAttribution`) · 371. `referral_conversions` (`ReferralConversion`) · 372. `affiliate_profiles` (`AffiliateProfile`) · 373. `affiliate_campaigns` (`AffiliateCampaign`) · 374. `affiliate_commissions` (`AffiliateCommission`) · 375. `reward_wallets` (`RewardWallet`) · 376. `reward_ledgers` (`RewardLedger` — *append-only*) · 377. `reward_redemptions` (`RewardRedemption`) · 378. `payout_requests` (`PayoutRequest`) · 379. `payout_transactions` (`PayoutTransaction`) · 380. `leaderboards` (`Leaderboard`) · 381. `leaderboard_entries` (`LeaderboardEntry`) · 382. `reward_fraud_alerts` (`RewardFraudAlert` — *+ shared `RewardAuditLog`*).

---

## Multi-Language Localization & Accessibility (Part 27 — 13 Planned Tables)
*(Reconcile `LocalizedContent` with Part 12 `QuestionTranslation` so one canonical translation layer serves Question Bank & all modules.)*

383. `supported_languages` (`SupportedLanguage`) · 384. `user_language_preferences` (`UserLanguagePreference`) · 385. `translation_keys` (`TranslationKey`) · 386. `translation_values` (`TranslationValue`) · 387. `localized_contents` (`LocalizedContent`) · 388. `translation_versions` (`TranslationVersion`) · 389. `translation_reviews` (`TranslationReview`) · 390. `translation_approvals` (`TranslationApproval`) · 391. `language_availabilities` (`LanguageAvailability`) · 392. `terminology_dictionaries` (`TerminologyDictionary`) · 393. `translation_providers` (`TranslationProvider`) · 394. `translation_quality_reports` (`TranslationQualityReport`) · 395. `accessibility_preferences` (`AccessibilityPreference`).

---

## AI Personalization, Journey & Adaptive Learning (Part 28 — 15 Net-New Tables)
*(Reconcile `TopicMasterySnapshot` with Part 7/11 `TopicPerformanceSummary` / analytics snapshots.)*

396. `student_learning_profiles` (`StudentLearningProfile`) · 397. `student_learning_preferences` (`StudentLearningPreference`) · 398. `student_journey_stages` (`StudentJourneyStage`) · 399. `student_learning_signals` (`StudentLearningSignal`) · 400. `recommendations` (`Recommendation`) · 401. `recommendation_reasons` (`RecommendationReason`) · 402. `recommendation_feedbacks` (`RecommendationFeedback`) · 403. `recommendation_rules` (`RecommendationRule`) · 404. `recommendation_model_versions` (`RecommendationModelVersion`) · 405. `personalized_learning_goals` (`PersonalizedLearningGoal`) · 406. `adaptive_difficulty_histories` (`AdaptiveDifficultyHistory`) · 407. `learning_paths` (`LearningPath`) · 408. `learning_path_steps` (`LearningPathStep`) · 409. `personalization_consents` (`PersonalizationConsent`) · 410. `personalization_audit_logs` (`PersonalizationAuditLog`).
