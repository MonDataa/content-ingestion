# Initial migration for Shows model
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Show',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('partner_id', models.IntegerField(db_index=True, unique=True)),
                ('title', models.CharField(db_index=True, max_length=255)),
                ('language', models.CharField(blank=True, max_length=50, null=True)),
                ('runtime', models.IntegerField(blank=True, null=True)),
                ('premiered', models.DateField(blank=True, null=True)),
                ('genre', models.CharField(blank=True, max_length=255, null=True)),
                ('status', models.CharField(blank=True, max_length=50, null=True)),
                ('officialSite', models.URLField(blank=True, null=True)),
                ('summary', models.TextField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True, db_index=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('synced_at', models.DateTimeField(blank=True, null=True)),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
        migrations.AddIndex(
            model_name='show',
            index=models.Index(fields=['partner_id'], name='shows_show_partner_id_idx'),
        ),
        migrations.AddIndex(
            model_name='show',
            index=models.Index(fields=['created_at'], name='shows_show_created_at_idx'),
        ),
        migrations.AddIndex(
            model_name='show',
            index=models.Index(fields=['title'], name='shows_show_title_idx'),
        ),
    ]
