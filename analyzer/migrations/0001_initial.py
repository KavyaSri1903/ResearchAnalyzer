from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [migrations.CreateModel(name='ResearchAnalysis', fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')), ('title', models.CharField(max_length=255)), ('uploaded_file', models.FileField(blank=True, null=True, upload_to='research_papers/')), ('source_text', models.TextField(blank=True)), ('summary', models.TextField(blank=True)), ('keywords', models.TextField(blank=True)), ('key_findings', models.TextField(blank=True)), ('research_gaps', models.TextField(blank=True)), ('future_scope', models.TextField(blank=True)), ('created_at', models.DateTimeField(auto_now_add=True)), ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='research_analyses', to=settings.AUTH_USER_MODEL))], options={'ordering': ['-created_at']})]