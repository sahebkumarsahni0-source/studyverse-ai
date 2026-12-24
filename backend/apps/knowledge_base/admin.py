from django.contrib import admin

from .models import (
    EmbeddingMigrationJob,
    EmbeddingModelRegistry,
    KnowledgeChunk,
    KnowledgeEmbedding,
    KnowledgeItem,
    KnowledgeVersion,
    RetrievalAuditLog,
)

admin.site.register(EmbeddingModelRegistry)
admin.site.register(KnowledgeItem)
admin.site.register(KnowledgeVersion)
admin.site.register(KnowledgeChunk)
admin.site.register(KnowledgeEmbedding)
admin.site.register(EmbeddingMigrationJob)
admin.site.register(RetrievalAuditLog)
