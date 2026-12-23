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
    # Correzione layout IT: conserva transizione e quattro pulsanti nelle larghezze ridotte.
    ui=root/'flutter_ui/lib/main.dart'
    data=ui.read_bytes()
    old=b"""          Text(
            'Loghi in sovrimpressione',
            style: TextStyle(
              fontSize: 11.5,
              fontWeight: FontWeight.w700,
              color: _p.textMuted,
            ),
          ),
          const SizedBox(width: 6),"""
    new=b"""          Flexible(
            child: Tooltip(
              message: 'Loghi in sovrimpressione',
              child: Text(
                'Loghi',
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: TextStyle(
                  fontSize: 11.5,
                  fontWeight: FontWeight.w700,
                  color: _p.textMuted,
                ),
              ),
            ),
          ),
          const SizedBox(width: 6),"""
    if data.count(old)!=1:
        sys.exit('Frammento layout non corrispondente.')
    corrected=data.replace(old,new,1)
    if hashlib.sha256(corrected).hexdigest()!='3a90e06880427cf55cd3d8e0c534e77a51c7efc716a45e9033764222d1503d11':
        sys.exit('Verifica correzione layout fallita.')
    ui.write_bytes(corrected)
    print('Correzione layout loghi verificata.')
    # Supporta anche le dipendenze bloccate a un commit senza tag (x264, waveform, HTML).
    dep_script=root/'scripts/build-dependencies.ps1'
    dep_data=dep_script.read_bytes()
    dep_old=b"        Invoke-GitChecked @('clone', '--depth', '1', '--branch', $dependency.tag, $dependency.url, $source) | Out-Host"
    dep_new=b"""        if ($dependency.PSObject.Properties['tag'] -and $dependency.tag) {
            Invoke-GitChecked @('clone', '--depth', '1', '--branch', $dependency.tag, $dependency.url, $source) | Out-Host
        } else {
            Invoke-GitChecked @('init', $source) | Out-Host
            Invoke-GitChecked @('-C', $source, 'remote', 'add', 'origin', $dependency.url) | Out-Host
            Invoke-GitChecked @('-C', $source, 'fetch', '--depth', '1', 'origin', $dependency.commit) | Out-Host
            Invoke-GitChecked @('-C', $source, 'checkout', '--detach', 'FETCH_HEAD') | Out-Host
        }"""
    if dep_data.count(dep_old)!=1:
        sys.exit('Frammento dipendenze originale non corrispondente.')
    dep_script.write_bytes(dep_data.replace(dep_old,dep_new,1))
    print('Correzione recupero dipendenze senza tag applicata; controllo dei commit invariato.')
    # FFmpeg collega mbedTLS nel test iniziale: costruiscila prima della configurazione.
    dep_data=dep_script.read_bytes()
    ff_old=b'if (-not $SkipFFmpeg) {'
    ff_new=b"""if (-not $SkipFFmpeg) {
    & (Join-Path $PSScriptRoot 'build-stream-dependencies.ps1') -SdkRoot $SdkRoot
    foreach ($lib in @('libmbedtls.a','libmbedx509.a','libmbedcrypto.a','libeverest.a','libp256m.a')) {
        if (-not (Test-Path -LiteralPath (Join-Path $prefix "lib/$lib"))) { throw "FFmpeg prerequisite missing: $lib" }
    }"""
    log_old=b'        throw "FFmpeg failed: $($result.log)"'
    log_new=b"""        $configLog = Join-Path $ProjectRoot 'out/build/ffmpeg-arm64/ffbuild/config.log'
        if (Test-Path -LiteralPath $configLog) {
            Copy-Item -LiteralPath $configLog -Destination (Join-Path $logs 'ffmpeg-config.log') -Force
            Get-Content -LiteralPath $configLog -Tail 100 | Out-Host
        }
        throw "FFmpeg failed: $($result.log)"
"""
    if dep_data.count(ff_old)!=1 or dep_data.count(log_old)!=1:
        sys.exit('Frammenti FFmpeg originali non corrispondenti.')
    dep_script.write_bytes(dep_data.replace(ff_old,ff_new,1).replace(log_old,log_new,1))
    print('Ordine build mbedTLS/FFmpeg corretto, diagnostica configure attivata.')
    # LuaJIT 2.1: aggiunge la revisione ufficiale mancante al lock delle dipendenze.
    dep_lock=root/'dependencies-lock.json'
    dep_spec=json.loads(dep_lock.read_text(encoding='utf-8'))
    if any(d['name']=='luajit' for d in dep_spec['sources']):
        sys.exit('LuaJIT gia presente nel lock: verifica necessaria.')
    dep_spec['sources'].append({'name':'luajit','url':'https://github.com/LuaJIT/LuaJIT.git','commit':'b82d612fe6d4d9901e63cb9fb9d7ddd201b03180','license':'MIT'})
    dep_lock.write_text(json.dumps(dep_spec,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    lua_script=root/'scripts/build-luajit.ps1'
    lua_data=lua_script.read_bytes()
    marker=b'Write-Host "SWIG: $swigExe"'
    if lua_data.count(marker)!=1:
        sys.exit('Script LuaJIT originale non corrispondente.')
    notice=b"""$luajitLicenseDir = Join-Path $ProjectRoot 'android/app/src/main/assets/licenses/luajit'
New-Item -ItemType Directory -Force -Path $luajitLicenseDir | Out-Null
Copy-Item -LiteralPath (Join-Path $upstream 'COPYRIGHT') -Destination (Join-Path $luajitLicenseDir 'COPYRIGHT') -Force
Write-Host "SWIG: $swigExe"
"""
    lua_script.write_bytes(lua_data.replace(marker,notice,1))
    print('LuaJIT 2.1 aggiunta con commit fissato e licenza inclusa.')
    print(f"Traduzione applicata e verificata: {len(M['files'])} file, {M['literal_changes']} occorrenze.")
if __name__=='__main__': main()
