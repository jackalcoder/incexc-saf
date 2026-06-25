from django.db import models


class Article(models.Model):
    STATUS_CHOICES = [
        ('pendente', 'PENDENTE'),
        ('aprovado', 'APROVADO'),
        ('rejeitado', 'REJEITADO'),
    ]

    titulo = models.TextField()
    resumo = models.TextField()
    doi = models.CharField(max_length=512, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pendente')
    vies_concluido = models.BooleanField(default=False)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.titulo[:80]
