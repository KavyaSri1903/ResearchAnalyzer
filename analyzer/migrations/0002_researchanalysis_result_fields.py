from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('analyzer', '0001_initial')]
    operations = [migrations.AddField(model_name='researchanalysis', name='important_results', field=models.TextField(blank=True)), migrations.AddField(model_name='researchanalysis', name='limitations', field=models.TextField(blank=True)), migrations.AddField(model_name='researchanalysis', name='methodology', field=models.TextField(blank=True)), migrations.AddField(model_name='researchanalysis', name='strengths', field=models.TextField(blank=True)), migrations.AddField(model_name='researchanalysis', name='suggested_research_ideas', field=models.TextField(blank=True))]