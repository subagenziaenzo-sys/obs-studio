# OBS Android IT — v0.7.0 (localizzazione sperimentale)

Adattamento italiano **non ufficiale**, basato sul progetto open source di derlis189:
https://github.com/derlis189/Obs-Studio---Android-/releases/tag/v0.7.0

Base esatta: `2f9b492aee6410dd27c18adc5567a4b91c4ce2cc`.
Licenza della patch: GPL-2.0-or-later. Conservare tutti gli avvisi e le licenze originali. Non è un'app ufficiale di OBS Project.

## Contenuto
- `italiano-v0.7.0.patch`: modifica della base originale (28 file, 1.047 traduzioni letterali, oltre a impostazione lingua, nome launcher e risorse).
- `applica.py`: controlla il commit originale, gli SHA-256 e la validità della patch; verifica gli SHA-256 dei file risultanti.
- `.github/workflows/compila-apk.yml`: progetto di automazione compilazione ARM64, basato sul workflow e sugli script upstream. Avvio manuale; nessuna distribuzione pubblica automatica.
- `manifest.json`: tracciamento delle modifiche; `traduzioni.tsv`: glossario.
- `COPYING`: licenza originale GPL.

## Funzioni interessate
Interfacce Flutter (predefinita) e Compose: scene, sorgenti, proprietà, filtri, mixer, transizioni, diretta, multistreaming, registrazione, replay, pannelli browser, tabellone, loghi, titoli, temperatura, modalità sicura, collegamento PC. Controlli principali di acquisizione Android e messaggi del motore dirette. Impostazione della lingua italiana per il motore libobs mobile e per i componenti standard Flutter.

Le funzionalità appartengono al progetto originale, non sono nuove implementazioni. I nomi memorizzati nelle scene già create non sono cambiati. Qt Desktop e plugin personalizzati o stringhe dinamiche possono ancora mostrare spagnolo/inglese: l'adattamento non copre il 100% del progetto.

## Come ottenere l'APK senza un PC
1. Creare un repository GitHub dedicato e caricare i file di questo archivio **alla radice del repository**, preservando la cartella nascosta `.github/workflows/`.
2. Aprire la scheda **Actions**, scegliere **Compila OBS Android IT (v0.7.0)**, quindi **Run workflow**.
3. Attendere l'esito. Solo una compilazione verde con artefatto `OBS-Android-IT-APK` contiene un APK effettivamente creato e con firma verificata. Scaricare e decomprimere l'artefatto.
4. Sul tablet Android ARM64, aprire `OBS_Android_IT_v0.7.0_ARM64_debug.apk`. Verificare che il file provenga dal proprio workflow e sia integro. Android potrebbe richiedere l'autorizzazione per installare da quella specifica fonte. Non disabilitare Play Protect.
5. Concedere i permessi di fotocamera e microfono solo durante l'utilizzo. Iniziare con una scena di prova, registrazione locale a 720p30, e solo dopo una live non in elenco su YouTube impostando server e chiave di streaming in **Impostazioni → Diretta**. Non pubblicare né condividere la chiave.

Se l'app originale è già installata, il nuovo debug APK potrebbe avere una firma differente: Android rifiuterà l'aggiornamento. Esportare e conservare la configurazione originale prima di valutare una disinstallazione. Non rimuovere l'app funzionante finché la compilazione italiana non sia disponibile e testata.

### Limiti della compilazione
Il workflow richiede un runner Windows, SDK Android 36, NDK 29, Java 21, Flutter e Qt fissati da upstream. Potrebbe durare molto, anche fino al limite configurato di 180 minuti; verificare i limiti e i costi del proprio account prima di lanciarlo. Il workflow non incorpora il runtime proprietario NDI (importarlo separatamente da una fonte autorizzata, se necessario). Lo stesso vale per eventuali altre dipendenze non redistribuibili. Non è stata validata la parità binaria con l'APK 0.7.0 RustMedia + NDI. Per una distribuzione pubblica dell'APK verificare tutte le licenze combinate e fornire il sorgente corrispondente; consultare `docs/LICENCIAS.md` del repository originale.

## Uso locale (per sviluppo)
```bash
git clone --config core.autocrlf=false --no-checkout https://github.com/derlis189/Obs-Studio---Android-.git port
git -C port checkout --detach 2f9b492aee6410dd27c18adc5567a4b91c4ce2cc
python applica.py port --check-only
python applica.py port
```
Seguire poi il README e i prerequisiti upstream. Prima di compilare: `flutter pub get` nel modulo Flutter, analisi e test. Controllare i log della compilazione e validare la compatibilità UVC, NDI, audio, registrazione, replay e dirette sul dispositivo.

## Stato della verifica (23 dicembre 2026)
Verificate le impronte Git dei sorgenti originali consultati. La patch è stata applicata con `git apply --check` e applicata in una seconda copia indipendente, con contenuti identici ai sorgenti italiani previsti. XML e YAML modificati sono validi. **Non è stato prodotto né testato un APK** in questa sessione: mancano SDK Android/Flutter/Qt e l'accesso GitHub per avviare il workflow. La traduzione è una base di sviluppo, non una release pronta per la diretta.

Il progetto originale è sperimentale; non sostituire una regia funzionante senza test su Android ARM64.
