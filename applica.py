#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Applica e verifica la traduzione sulla copia originale esatta della release."""
import argparse, hashlib, json, pathlib, subprocess, sys
HERE=pathlib.Path(__file__).resolve().parent
M=json.loads((HERE/'manifest.json').read_text(encoding='utf-8'))

def run(*a, cwd):
    return subprocess.check_output(a,cwd=cwd,text=True).strip()

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repository',type=pathlib.Path,help='Cartella del clone originale')
    parser.add_argument('--check-only',action='store_true',help='Verifica senza scrivere')
    args=parser.parse_args()
    root=args.repository.resolve()
    commit=run('git','rev-parse','HEAD',cwd=root)
    if commit!=M['commit']:
        sys.exit(f'Versione non compatibile: {commit}. Richiesto {M["commit"]}.')
    for f in M['files']:
        p=root/f['path']
        if not p.is_file() or digest(p)!=f['base_sha256']:
            sys.exit('File base assente o modificato: '+f['path']+' — usa un clone pulito con core.autocrlf=false.')
    patch=HERE/'italiano-v0.7.0.patch'
    subprocess.run(['git','apply','--check',str(patch)],cwd=root,check=True)
    if args.check_only:
        print('Controllo pre-applicazione riuscito. Nessuna modifica.')
        return
    subprocess.run(['git','apply',str(patch)],cwd=root,check=True)
    for f in M['files']:
        if digest(root/f['path'])!=f['modified_sha256']:
            sys.exit('Verifica post-applicazione non riuscita: '+f['path'])
    print(f"Traduzione applicata e verificata: {len(M['files'])} file, {M['literal_changes']} occorrenze.")
if __name__=='__main__': main()
