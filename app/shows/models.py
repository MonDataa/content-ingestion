from django.db import models


class Show(models.Model):
    """Model representing a TV show from a partner API."""
    
    partner_id = models.IntegerField(unique=True, db_index=True)
    title = models.CharField(max_length=255, db_index=True)
    language = models.CharField(max_length=50, null=True, blank=True)
    runtime = models.IntegerField(null=True, blank=True)
    premiered = models.DateField(null=True, blank=True)
    
    # Metadata
    genre = models.CharField(max_length=255, null=True, blank=True)
    status = models.CharField(max_length=50, null=True, blank=True)
    officialSite = models.URLField(max_length=500, null=True, blank=True)
    summary = models.TextField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Last sync timestamp
    synced_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['partner_id']),
            models.Index(fields=['created_at']),
            models.Index(fields=['title']),
        ]
    
    def __str__(self):
        return f"{self.title} (Partner ID: {self.partner_id})"
    
    def save(self, *args, **kwargs):
        """Override save to update synced_at."""
        from django.utils import timezone
        if not self.pk:  # New object
            self.synced_at = timezone.now()
        super().save(*args, **kwargs)
