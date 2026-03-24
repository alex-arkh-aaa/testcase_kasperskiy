import pymorphy2
from collections import defaultdict
import openpyxl

class WordStatisticsCollector:
    def __init__(self):
        self.morph = pymorphy2.MorphAnalyzer()
        self.data = defaultdict(dict)  # {word: {line_num: count, 'total': count}}
        self.total_lines = 0

    def process_file(self, file_path: str):
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f):
                self.total_lines = line_num + 1
                words = self._extract_words(line)
                for raw_word in words:
                    lemma = self._normalize_word(raw_word)
                    self._add_occurrence(lemma, line_num)

    def _extract_words(self, line: str) -> list:
        words = line.lower().split()
        return [w.strip('.,!?;:()[]"\'') for w in words if w.strip()]

    def _normalize_word(self, word: str) -> str:
        return self.morph.parse(word)[0].normal_form

    def _add_occurrence(self, word: str, line_num: int):
        self.data[word][line_num] = self.data[word].get(line_num, 0) + 1
        self.data[word]['total'] = self.data[word].get('total', 0) + 1

    def export_to_excel(self, output_path: str):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Word Statistics"

        ws['A1'] = 'Словоформа'
        ws['B1'] = 'Всего в документе'
        ws['C1'] = 'По строкам'

        row = 2
        for word in sorted(self.data.keys()):
            counts = self.data[word]
            line_counts = [str(counts.get(i, 0)) for i in range(self.total_lines)]
            ws[f'A{row}'] = word
            ws[f'B{row}'] = counts.get('total', 0)
            ws[f'C{row}'] = ','.join(line_counts)
            row += 1

        wb.save(output_path)