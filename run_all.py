"""Run real tests and save evidence. No test result is assumed."""
import argparse
import importlib.util
import os
from pathlib import Path
import subprocess
import shutil
import sys
from datetime import datetime
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent


def run(name, args, folder, env):
    command = [sys.executable, '-m', 'pytest', '-v', *args,
               '--junitxml=' + str(folder / (name + '.xml'))]
    print('\n' + ' '.join(command), flush=True)
    with (folder / (name + '.txt')).open('w', encoding='utf-8') as log:
        log.write('Command: ' + ' '.join(command) + '\n')
        process = subprocess.Popen(command, cwd=ROOT, env=env,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   text=True, errors='replace')
        for line in process.stdout:
            print(line, end='', flush=True)
            log.write(line)
        code = process.wait()
        log.write('\nExit code: ' + str(code) + '\n')
    return code


def read_results(folder):
    results = {}
    for name in ['baseline', 'independent', 'hardening']:
        file = folder / (name + '.xml')
        if not file.exists():
            continue
        for case in ET.parse(file).iter('testcase'):
            module = case.get('classname', '').split('.')[-1]
            function = case.get('name', '').split('[')[0]
            if not module.startswith('test_') or not function.startswith('test_'):
                continue  # Collection errors are not individual executed cases.
            status = 'P'
            detail = ''
            for tag, label in [('error', 'B'), ('failure', 'F'), ('skipped', 'S')]:
                element = case.find(tag)
                if element is not None:
                    status = label
                    detail = (element.get('message') or element.text or '')[:500]
                    break
            key = (module[5:], function[5:])
            results.setdefault(key, {})[case.get('name')] = (status, detail)
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--visible', action='store_true', help='Show Chrome while testing')
    parser.add_argument('--firefox', action='store_true', help='Also repeat UI tests in Firefox')
    args = parser.parse_args()
    folder = ROOT / 'reports' / datetime.now().strftime('%Y%m%d_%H%M%S')
    folder.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, SAVE_EVIDENCE='1', EVIDENCE_DIR=str(folder / 'screenshots'),
               HEADLESS='0' if args.visible else '1', BROWSER='chrome')
    coverage = ['--cov=flaskr', '--cov-branch', '--cov-report=term-missing',
                '--cov-report=html:' + str(folder / 'coverage'),
                '--cov-report=xml:' + str(folder / 'coverage.xml')]
    if importlib.util.find_spec('pytest_cov') is None:
        coverage = []
    code = run('baseline', ['qa_tests', *coverage], folder, env)
    if code not in (0, 1):
        run('independent', ['qa_tests/static', 'qa_tests/integration/test_schema.py'], folder, env)
    run('hardening', ['qa_tests/security/test_hardening.py', '-m', 'hardening'], folder, env)
    if args.firefox:
        firefox = dict(env, BROWSER='firefox', EVIDENCE_DIR=str(folder / 'firefox_screenshots'))
        run('firefox', ['qa_tests', '-m', 'ui'], folder, firefox)
    from update_report import update
    update(ROOT / 'documentation' / 'Report_Template.docx', folder, read_results(folder))
    office = shutil.which('libreoffice') or shutil.which('soffice')
    if office:
        subprocess.run([office, '-env:UserInstallation=' + (folder / 'office_profile').as_uri(),
                        '--headless', '--convert-to', 'pdf', '--outdir', str(folder),
                        str(folder / 'SQE_Execution_Report.docx')], check=False)
    print('\nReports and updated Word document:', folder)
    print('GitHub collaboration and Actions must be verified separately.')
    return code


if __name__ == '__main__':
    sys.exit(main())
