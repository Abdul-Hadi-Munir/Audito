"""Update the existing report from actual JUnit results and browser captures."""
from collections import Counter
from pathlib import Path
import html
import platform
import re
import xml.etree.ElementTree as ET
from docx import Document
from docx.shared import Inches
from copy import deepcopy
from docx.text.paragraph import Paragraph


def replace(paragraph, text):
    if paragraph.runs:
        paragraph.runs[0].text = text
        for run in paragraph.runs[1:]:
            run.text = ''
    else:
        paragraph.add_run(text)


def cell_text(cell, value):
    replace(cell.paragraphs[0], value)
    for paragraph in cell.paragraphs[1:]:
        replace(paragraph, '')


def count_ids(text):
    numbers = re.findall(r'\d+', text)
    return int(numbers[-1]) - int(numbers[0]) + 1


def update(template, folder, results):
    doc = Document(template)
    paragraphs = doc.paragraphs
    total = Counter()
    category_names = ['Unit', 'Integration', 'Techniques', 'UI', 'Security', 'Non-functional', 'Static']
    counts = {name: Counter() for name in category_names}
    rows_html = []
    problems = []
    for index in range(18, 26):
        for row in doc.tables[index].rows[1:]:
            cells = row.cells
            ids, reference = cells[0].text, cells[1].text.splitlines()
            module, function = reference[0], reference[1]
            category = ('Unit' if index == 18 else 'Integration' if index in (19, 20)
                        else 'Techniques' if index in (21, 22) else 'UI' if index == 23
                        else 'Security' if index == 24 else 'Static' if module == 'source_checks'
                        else 'Non-functional')
            n = count_ids(ids)
            observed = results.get((module, function), {})
            tally = Counter(status for status, detail in observed.values())
            missing = n - sum(tally.values())
            if missing < 0:
                raise ValueError('Unexpected number of test results for ' + module + '/' + function)
            if missing:
                tally['OPT' if module == 'hardening' else 'NV'] += missing
            status = next(iter(tally)) if len(tally) == 1 else ', '.join(f'{v} {k}' for k, v in tally.items())
            cell_text(cells[3], status)
            total.update(tally)
            counts[category].update(tally)
            rows_html.append((ids, module + '/' + function, status))
            for name, (state, detail) in observed.items():
                if state in ('F', 'B', 'S'):
                    problems.append((module + '/' + name, state, detail))
    for row in doc.tables[14].rows[1:]:
        cells = row.cells
        name = cells[0].text
        tally = total if name == 'Total' else counts[name]
        cell_text(cells[2], str(tally['P']))
        cell_text(cells[3], '; '.join(f'{tally[k]} {k}' for k in ('F','B','S','NV','OPT') if tally[k]) or '—')
    cell_text(doc.tables[14].rows[0].cells[3], 'Other outcomes')
    summary = ', '.join(f'{total[k]} {label}' for k,label in [('P','passed'),('F','failed'),('B','blocked'),('S','skipped'),('NV','not verified'),('OPT','optional not run')] if total[k])
    replace(paragraphs[14], f'The test suite contains 98 designed cases across 27 files, including two optional security checks. Recorded execution outcomes: {summary}.')
    replace(paragraphs[155], f'The execution environment was {platform.system()}, Python {platform.python_version()}. Test results were imported from pytest JUnit records. The original application source was retained.')
    replace(paragraphs[157], 'python run_all.py')
    replace(paragraphs[158], 'See the baseline and hardening execution logs.')
    replace(paragraphs[159], summary)
    replace(paragraphs[160], 'Listing 7.1. Recorded execution summary.')
    replace(paragraphs[161], 'The latest execution logs and individual test outcomes are retained with the report. Collection and setup errors are not counted as assertion failures.')
    replace(paragraphs[163], 'Results are presented by test category and case ID. Failed checks require investigation; unexecuted or blocked cases do not establish application behavior.')
    replace(paragraphs[199], 'The project uses pytest, Selenium WebDriver, fixtures and a page object to test Flaskr. Recorded execution outcomes: ' + summary + '. GitHub collaboration and CI require separate verification.')
    replace(paragraphs[201], 'Future work includes investigating unresolved test outcomes and reviewing coverage gaps. Repository integration and cross-browser results are recorded separately.')
    for i in [204,208,211,214,217,222,225,229]:
        replace(paragraphs[i], 'P = Passed; F = Failed; B = Blocked (setup/error); S = Skipped; NV = Not verified; OPT = Optional, not run.')
    replace(paragraphs[226], 'The optional hardening checks cover CSRF protection and generic login errors. Outcomes appear in the table above.')
    replace(paragraphs[109], 'The pytest hook captures failed browser tests and, when evidence recording is enabled, successful browser tests. The end-to-end workflow also records each completed post operation.')
    replace(paragraphs[234], 'Failed or blocked checks are recorded in the execution logs and Appendix D. Failure analysis is required before classifying an application defect.')
    replace(paragraphs[236], 'Appendix C retains the initial verification evidence; Appendix D records the latest execution.')
    cell_text(doc.tables[0].rows[4].cells[1], 'See recorded execution outcomes')
    coverage = folder / 'coverage.xml'
    cov_text = 'Coverage report not available.'
    if coverage.exists():
        root = ET.parse(coverage).getroot()
        cov_text = f'Line coverage: {float(root.get("line-rate", 0))*100:.1f}%; branch coverage: {float(root.get("branch-rate", 0))*100:.1f}%.'
    images = sorted((folder / 'screenshots').glob('*.png'))
    for r, text in [(1,'baseline.xml; hardening.xml; execution logs'),(2,cov_text),(3,f'{len(images)} actual browser captures'),(4,'See Appendix D and screenshots folder')]:
        cell_text(doc.tables[15].rows[r].cells[1], text)
    cell_text(doc.tables[17].rows[1].cells[1], 'See Chapter 7 and Appendix D for current test outcomes.')
    cell_text(doc.tables[17].rows[2].cells[1], 'Main-branch tutorial source; runtime compatibility is assessed by the recorded tests.')
    cell_text(doc.tables[17].rows[3].cells[1], 'The two optional security-hardening checks are reported separately in Appendix A.')
    cell_text(doc.tables[17].rows[7].cells[1], cov_text)
    cell_text(doc.tables[26].rows[4].cells[1], 'See baseline.txt and current JUnit result')
    cell_text(doc.tables[26].rows[4].cells[2], 'Recorded')
    cell_text(doc.tables[26].rows[5].cells[1], f'{len(images)} browser evidence captures; CI unverified')
    cell_text(doc.tables[26].rows[6].cells[2], 'See security case outcomes')
    # The existing chapters and references have fixed page breaks.
    toc_reference = next(p for p in paragraphs if p.text.startswith('References\t'))
    new_entry = deepcopy(toc_reference._p)
    toc_reference._p.addnext(new_entry)
    replace(Paragraph(new_entry, toc_reference._parent), 'Appendix D. Latest Execution Evidence\t29')
    doc.add_page_break()
    doc.add_heading('Appendix D. Latest Execution Evidence', level=1)
    doc.add_paragraph(summary + '. ' + cov_text)
    doc.add_paragraph('Detailed pytest output and JUnit XML are provided in the accompanying execution folder.')
    for log in sorted(folder.glob('*.txt')):
        last_lines = log.read_text(encoding='utf-8').splitlines()[-8:]
        outcome = next((line.strip() for line in reversed(last_lines) if line.startswith('=') and line.endswith('=')), '')
        exit_line = next((line.strip() for line in reversed(last_lines) if line.startswith('Exit code:')), '')
        doc.add_paragraph(f'{log.stem}: {outcome.strip("= " )} {exit_line}.')
    if problems:
        doc.add_heading('D.1 Failed, blocked and skipped checks', level=2)
        for name, state, detail in problems:
            doc.add_paragraph(f'{state}: {name}. {detail}')
    if images:
        doc.add_heading('D.2 Browser execution captures', level=2)
        for i, path in enumerate(images, 1):
            doc.add_picture(str(path), width=Inches(6.1))
            doc.add_paragraph(f'Figure D.{i}. {path.stem.replace("_", " ")}')
    doc.save(folder / 'SQE_Execution_Report.docx')
    escape = html.escape
    content = ['<!doctype html><meta charset="utf-8"><title>SQE test results</title><style>body{font:15px Arial;max-width:1000px;margin:35px auto;color:#222}table{border-collapse:collapse;width:100%}td,th{border:1px solid #bbb;padding:7px;text-align:left}img{max-width:90%}</style>', '<h1>Flaskr — Test execution results</h1>', '<p>' + escape(summary + '. ' + cov_text) + '</p>', '<table><tr><th>Case</th><th>Test</th><th>Outcome</th></tr>']
    for row in rows_html:
        content.append('<tr>' + ''.join('<td>'+escape(x)+'</td>' for x in row) + '</tr>')
    content.append('</table><h2>Execution logs</h2>')
    for path in sorted(folder.glob('*.txt')):
        content.append(f'<p><a href="{escape(path.name)}">{escape(path.name)}</a></p>')
    for path in images:
        content.append(f'<h3>{escape(path.stem)}</h3><img src="screenshots/{escape(path.name)}">')
    (folder / 'results.html').write_text('\n'.join(content), encoding='utf-8')
    print('Recorded outcomes:', summary)
