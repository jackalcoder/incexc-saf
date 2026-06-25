from django.shortcuts import get_object_or_404, redirect, render
from .models import Article


CRITERIOS = [
    ('inc01', 'ESTUDOS QUE ANALISEM OS AGENTES ENVOLVIDOS NA CADEIA DE PRODUÇÃO DO SAF (PRODUTORES DE MATÉRIA-PRIMA AGRÍCOLA, USINAS DE PROCESSAMENTO, COMPANHIAS AÉREAS E COMUNIDADES RURAIS/POPULAÇÕES AFETADAS) ENGBANDO AS ETAPAS AGRÍCOLA, INDUSTRIAL E DE PRODUTO FINAL.'),
    ('inc02', 'ARTIGOS QUE INVESTIGUEM, MENSUREM OU DISCUTAM OS IMPACTOS SOCIAIS (CONDIÇÕES DE TRABALHO, SEGURANÇA ALIMENTAR, DIREITOS TERRITORIAIS, SAÚDE LOCAL) E/OU AMBIENTAIS (EMISSÕES DE GEE, ILUC, CONSUMO HÍDRICO, IMPACTO NA BIODIVERSIDADE) GERADOS PELA IMPLEMENTAÇÃO DO SAF.'),
    ('inc03', 'PESQUISAS QUE ABORDEM O CONTEXTO GLOBAL DE PRODUÇÃO, COM ÊNFASE EM PAÍSES RELEVANTES NA PRODUÇÃO DE BIOMASSA (BRASIL, EUA, UE, SUDESTE ASIÁTICO), E QUE CONSIDEREM MARCOS REGULATÓRIOS ATUAIS (EX: CORSIA, RENOVABIO) E ROTAS TECNOLÓGICAS RECONHECIDAS (HEFA, FT, ATJ, SIP, HIDROGÊNIO VERDE).'),
    ('exc01', 'ESTUDOS CUJO FOCO EXCLUSIVO SEJA EM COMBUSTÍVEIS DE AVIAÇÃO FÓSSEIS (QAV TRADICIONAL) SEM APRESENTAR COMPARATIVOS, MITIGAÇÃO OU RELAÇÃO DIRETA COM O SAF.'),
    ('exc02', 'PESQUISAS ESTRITAMENTE VOLTADAS À VIABILIDADE ECONÔMICA, TESTES MECÂNICOS E AERODINÂMICOS DE MOTORES DE AERONAVES, QUE NÃO ABORDEM OS IMPACTOS SOCIOAMBIENTAIS OU A CADEIA PRODUTIVA.'),
    ('exc03', 'ARTIGOS QUE ABORDEM BIOCOMBUSTÍVEIS EM GERAL (COMO ETANOL AUTOMOTIVO OU BIODIESEL RODOVIÁRIO) MAS QUE NÃO FAÇAM UMA RELAÇÃO DIRETA COM O COMBUSTÍVEL DE AVIAÇÃO SUSTENTÁVEL (SAF).'),
]

VIES_PERGUNTAS = [
    ('q1', 'Q1: O ESTUDO DECLARA CLARAMENTE SEUS OBJETIVOS E HIPÓTESES?'),
    ('q2', 'Q2: A METODOLOGIA UTILIZADA É ADEQUADA PARA OS OBJETIVOS DO ESTUDO?'),
    ('q3', 'Q3: OS RESULTADOS SÃO APRESENTADOS DE FORMA TRANSPARENTE E SEM OMISSÕES RELEVANTES?'),
]


def triagem_list(request):
    artigos = Article.objects.filter(status='pendente')
    total = Article.objects.count()
    aprovados = Article.objects.filter(status='aprovado').count()
    rejeitados = Article.objects.filter(status='rejeitado').count()
    return render(request, 'triagem_list.html', {
        'artigos': artigos,
        'total': total,
        'aprovados': aprovados,
        'rejeitados': rejeitados,
    })


def triagem_detail(request, pk):
    artigo = get_object_or_404(Article, pk=pk, status='pendente')
    erros = []

    if request.method == 'POST':
        respostas = {}
        for chave, _ in CRITERIOS:
            val = request.POST.get(chave)
            if val not in ('sim', 'nao'):
                erros.append(f'RESPONDA O CRITÉRIO {chave.upper()}.')
            else:
                respostas[chave] = val

        if not erros:
            inc_ok = all(respostas.get(c) == 'sim' for c, _ in CRITERIOS if c.startswith('inc'))
            exc_ok = all(respostas.get(c) == 'nao' for c, _ in CRITERIOS if c.startswith('exc'))
            artigo.status = 'aprovado' if (inc_ok and exc_ok) else 'rejeitado'
            artigo.save()

            proximo = Article.objects.filter(status='pendente').first()
            if proximo:
                return redirect('triagem_detail', pk=proximo.pk)
            return redirect('triagem_list')

    return render(request, 'triagem_detail.html', {
        'artigo': artigo,
        'criterios': CRITERIOS,
        'erros': erros,
    })


def vies_list(request):
    artigos = Article.objects.filter(status='aprovado', vies_concluido=False)
    concluidos = Article.objects.filter(status='aprovado', vies_concluido=True).count()
    return render(request, 'vies_list.html', {
        'artigos': artigos,
        'concluidos': concluidos,
    })


def vies_detail(request, pk):
    artigo = get_object_or_404(Article, pk=pk, status='aprovado', vies_concluido=False)
    erros = []

    if request.method == 'POST':
        for chave, _ in VIES_PERGUNTAS:
            val = request.POST.get(chave)
            if val not in ('sim', 'nao'):
                erros.append(f'RESPONDA A PERGUNTA {chave.upper()}.')

        if not erros:
            artigo.vies_concluido = True
            artigo.save()
            proximo = Article.objects.filter(status='aprovado', vies_concluido=False).first()
            if proximo:
                return redirect('vies_detail', pk=proximo.pk)
            return redirect('vies_list')

    return render(request, 'vies_detail.html', {
        'artigo': artigo,
        'perguntas': VIES_PERGUNTAS,
        'erros': erros,
    })
