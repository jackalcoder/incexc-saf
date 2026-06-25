"""
management command: load_saf_csv
Usage:
    python manage.py load_saf_csv --file "IMPACTOS SOCIAIS E AMBIENTAIS DA CADEIA DE PRODUÇÃO DO SAF.csv"

Reads columns: TÍTULO (or Título), RESUMO (or Resumo), DOI
"""
import csv
import os

from django.core.management.base import BaseCommand, CommandError

from saf_screening.models import Article


class Command(BaseCommand):
    help = 'CARREGA ARTIGOS DO CSV NO BANCO DE DADOS'

    def add_arguments(self, parser):
        parser.add_argument('--file', required=True, help='CAMINHO DO ARQUIVO CSV')
        parser.add_argument(
            '--encoding', default='utf-8-sig',
            help='ENCODING DO ARQUIVO (PADRÃO: utf-8-sig)'
        )
        parser.add_argument(
            '--skip-existing', action='store_true',
            help='PULA ARTIGOS COM DOI JÁ EXISTENTE NO BANCO'
        )

    def handle(self, *args, **options):
        filepath = options['file']
        encoding = options['encoding']
        skip = options['skip_existing']

        if not os.path.exists(filepath):
            raise CommandError(f'ARQUIVO NÃO ENCONTRADO: {filepath}')

        col_map = {}  # normalised_key -> actual_header

        created = 0
        skipped = 0
        errors = 0

        with open(filepath, newline='', encoding=encoding) as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                raise CommandError('ARQUIVO CSV SEM CABEÇALHO DETECTADO.')

            # Map headers case-insensitively
            for h in reader.fieldnames:
                norm = h.strip().upper()
                if norm in ('TÍTULO', 'TITULO', 'TITLE'):
                    col_map['titulo'] = h
                elif norm in ('RESUMO', 'ABSTRACT'):
                    col_map['resumo'] = h
                elif norm == 'DOI':
                    col_map['doi'] = h

            for required in ('titulo', 'resumo'):
                if required not in col_map:
                    raise CommandError(
                        f'COLUNA "{required.upper()}" NÃO ENCONTRADA. '
                        f'COLUNAS DISPONÍVEIS: {list(reader.fieldnames)}'
                    )

            for i, row in enumerate(reader, start=2):  # start=2: line 1 is header
                titulo = row.get(col_map['titulo'], '').strip()
                resumo = row.get(col_map['resumo'], '').strip()
                doi = row.get(col_map.get('doi', ''), '').strip() if 'doi' in col_map else ''

                if not titulo:
                    self.stderr.write(f'LINHA {i}: TÍTULO VAZIO — PULADA.')
                    errors += 1
                    continue

                if skip and doi and Article.objects.filter(doi=doi).exists():
                    skipped += 1
                    continue

                Article.objects.create(titulo=titulo, resumo=resumo, doi=doi)
                created += 1

        self.stdout.write(self.style.SUCCESS(
            f'CONCLUÍDO — CRIADOS: {created} | PULADOS: {skipped} | ERROS: {errors}'
        ))
