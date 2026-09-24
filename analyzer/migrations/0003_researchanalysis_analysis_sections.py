from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('analyzer', '0002_researchanalysis_result_fields')]
    operations = [migrations.AddField(model_name='researchanalysis', name='analysis_sections', field=models.JSONField(blank=True, default=list))]