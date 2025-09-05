from django_elasticsearch_dsl import Document, Index, fields
from django_elasticsearch_dsl.registries import registry
from .models import Job

job_index = Index('jobs')

@registry.register_document
class JobDocument(Document):
    employer = fields.ObjectField(properties={
        'id': fields.IntegerField(),
        'email': fields.TextField(),
    })

    class Index:
        name = 'jobs'  

    class Django:
        model = Job
        fields = [
            'id',
            'title',
            'description',
            'location',
            'salary',
        ]
