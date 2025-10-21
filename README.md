# PDF to Markdown Converter

Een Python script om PDF bestanden om te zetten naar Markdown formaat. Het script extraheert tekst, afbeeldingen, tabellen en code uit PDF bestanden en converteert deze naar Markdown die geschikt is voor Azure DevOps Wiki.

## Functionaliteiten

✅ **Tekst extractie** - Converteert alle tekst uit de PDF naar Markdown  
✅ **Afbeeldingen** - Extraheert afbeeldingen en slaat ze op als aparte bestanden  
✅ **Code detectie** - Herkent en formatteert code blocks automatisch  
✅ **Batch verwerking** - Converteer meerdere PDFs in één keer  
✅ **Logging** - Houdt een gedetailleerd log bij van alle conversies  
✅ **Foutafhandeling** - Robuuste error handling met duidelijke foutmeldingen  

## Vereisten

- **Python 3.11** of hoger
- **pip** (Python package installer)

## Installatie

### Stap 1: Python installeren

Als Python nog niet geïnstalleerd is:

**macOS:**
```bash
# Installeer Homebrew (als je die nog niet hebt)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Installeer Python
brew install python@3.11
```

**Windows:**
1. Download Python van https://www.python.org/downloads/
2. Run de installer
3. ✅ Vink "Add Python to PATH" aan tijdens installatie

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3.11 python3-pip
```

### Stap 2: Verificatie

Controleer of Python correct geïnstalleerd is:

```bash
python3 --version
# Moet Python 3.11.x of hoger tonen

pip3 --version
# Moet pip tonen
```

### Stap 3: Dependencies installeren

Navigeer naar de project directory en installeer de vereiste packages:

```bash
cd /pad/naar/PdfToMarkdown
pip3 install -r requirements.txt
```

Dit installeert:
- **PyMuPDF** (fitz) - Voor PDF verwerking
- **Pillow** - Voor afbeeldingen verwerking

## Gebruik

### Enkel bestand converteren

Converteer één PDF bestand:

```bash
python3 pdf_to_markdown.py /pad/naar/bestand.pdf
```

**Voorbeeld:**
```bash
python3 pdf_to_markdown.py /Users/gebruiker/Documents/mijn_document.pdf
```

**Resultaat:**
- `mijn_document.md` - De Markdown file
- `mijn_document_image1_1.png` - Geëxtraheerde afbeeldingen (als aanwezig)
- `mijn_document_image1_2.png` - etc.

### Meerdere bestanden converteren (Batch)

Converteer alle PDF bestanden in een directory:

```bash
python3 pdf_to_markdown.py --directory /pad/naar/directory
```

**Voorbeelden:**

```bash
# Alle PDFs in een specifieke folder
python3 pdf_to_markdown.py --directory /Users/gebruiker/Documents/pdfs

# Alle PDFs in de huidige directory
python3 pdf_to_markdown.py --directory .

# Alle PDFs in een relatief pad
python3 pdf_to_markdown.py --directory ./mijn_pdfs
```

### Help weergeven

Bekijk alle opties:

```bash
python3 pdf_to_markdown.py --help
```

## Output

### Markdown bestanden

- Worden opgeslagen in **dezelfde directory** als de originele PDF
- Hebben **exact dezelfde naam** als de PDF maar met `.md` extensie
- Bevatten:
  - Documenttitel (gebaseerd op bestandsnaam)
  - Paginanummers (voor multi-page documenten)
  - Alle tekst uit de PDF
  - Referenties naar geëxtraheerde afbeeldingen
  - Code blocks (automatisch gedetecteerd)

### Afbeeldingen

- Worden opgeslagen in **dezelfde directory** als de PDF
- Naamformaat: `bestandsnaam_imageX_Y.ext`
  - `X` = paginanummer
  - `Y` = afbeelding nummer op die pagina
  - `ext` = originele extensie (png, jpg, etc.)

### Log bestanden

Alle conversies worden gelogd naar:
```
~/logs/pdf_to_markdown.log
```

De log bevat:
- Timestamp van elke actie
- Welke bestanden verwerkt worden
- Aantal gevonden afbeeldingen
- Eventuele fouten of waarschuwingen
- Samenvatting van batch conversies

## Voorbeelden

### Voorbeeld 1: Enkel document

```bash
$ python3 pdf_to_markdown.py rapport.pdf

2025-10-21 14:30:15 - INFO - ============================================================
2025-10-21 14:30:15 - INFO - PDF to Markdown Converter Started
2025-10-21 14:30:15 - INFO - ============================================================
2025-10-21 14:30:15 - INFO - Processing PDF: rapport.pdf
2025-10-21 14:30:15 - INFO - Processing page 1/3
2025-10-21 14:30:15 - INFO - Found 2 images on page 1
2025-10-21 14:30:15 - INFO - Saved image: rapport_image1_1.png
2025-10-21 14:30:15 - INFO - Saved image: rapport_image1_2.png
2025-10-21 14:30:16 - INFO - Successfully converted rapport.pdf
2025-10-21 14:30:16 - INFO - Saved markdown to: rapport.md

✓ Conversion completed successfully!
```

### Voorbeeld 2: Batch conversie

```bash
$ python3 pdf_to_markdown.py --directory ./documenten

2025-10-21 14:35:20 - INFO - Found 5 PDF files to process
2025-10-21 14:35:20 - INFO - ============================================================
2025-10-21 14:35:20 - INFO - Processing: document1.pdf
2025-10-21 14:35:21 - INFO - ✓ Converted successfully
...
2025-10-21 14:35:30 - INFO - ============================================================
2025-10-21 14:35:30 - INFO - SUMMARY
2025-10-21 14:35:30 - INFO - ============================================================
2025-10-21 14:35:30 - INFO - Total files processed: 5
2025-10-21 14:35:30 - INFO - Successful: 5
2025-10-21 14:35:30 - INFO - Failed: 0
```

## Troubleshooting

### Probleem: "python3: command not found"

**Oplossing:**
- Controleer of Python correct geïnstalleerd is
- Probeer `python` in plaats van `python3`
- Herstart je terminal na installatie

### Probleem: "No module named 'fitz'"

**Oplossing:**
```bash
pip3 install -r requirements.txt
```

Of handmatig:
```bash
pip3 install PyMuPDF Pillow
```

### Probleem: "Permission denied"

**Oplossing:**
```bash
# Geef het script uitvoer rechten
chmod +x pdf_to_markdown.py

# Of gebruik python3 expliciet
python3 pdf_to_markdown.py bestand.pdf
```

### Probleem: Afbeeldingen worden niet geëxtraheerd

**Mogelijke oorzaken:**
- De PDF heeft geen afbeeldingen (alleen vectorgraphics)
- De afbeeldingen zijn embedded op een manier die PyMuPDF niet herkent
- Onvoldoende rechten om bestanden te schrijven

**Oplossing:**
- Check de log file voor specifieke foutmeldingen
- Controleer schrijfrechten in de doeldirectory

### Probleem: Code wordt niet herkend als code block

**Uitleg:**
Het script gebruikt heuristieken om code te detecteren (zoals `{`, `}`, `function`, `def`, etc.). Niet alle code wordt automatisch herkend.

**Oplossing:**
- Pas de Markdown handmatig aan na conversie
- Of pas de `detect_code_blocks()` functie aan met je eigen code patterns

### Probleem: Tabellen worden niet correct geconverteerd

**Uitleg:**
PDF tabel extractie is complex. Het script doet basis tekst extractie, maar complexe tabellen vereisen handmatige aanpassing.

**Mogelijke oplossing:**
Voor betere tabel ondersteuning kan het script uitgebreid worden met libraries zoals `tabula-py`.

## Tips voor Azure DevOps Wiki

1. **Afbeeldingen uploaden:** De geëxtraheerde afbeeldingen moeten ook naar je wiki repository
2. **Relatieve paden:** Zorg dat de afbeelding paden kloppen in je wiki structuur
3. **Markdown syntax:** Azure DevOps Wiki ondersteunt standaard Markdown
4. **Testen:** Test altijd eerst met één document voor je een batch runt

## Project Structuur

```
PdfToMarkdown/
├── pdf_to_markdown.py      # Hoofd script
├── requirements.txt         # Python dependencies
├── README.md               # Deze documentatie
└── .gitignore             # Git ignore bestand
```

## Technische Details

**Libraries gebruikt:**
- **PyMuPDF (fitz)**: Krachtige PDF processing library
- **Pillow**: Voor afbeeldingen verwerking

**Features:**
- Automatische detectie van code blocks
- Multi-page document ondersteuning
- Robuuste foutafhandeling
- Gedetailleerde logging
- Command-line interface met argparse

## Licentie

Dit script is gemaakt voor intern gebruik en kan vrij gebruikt worden binnen het team.

## Vragen of Problemen?

Check eerst:
1. De log file in `~/logs/pdf_to_markdown.log`
2. De troubleshooting sectie hierboven
3. Of alle dependencies correct geïnstalleerd zijn

---

**Versie:** 1.0  
**Datum:** 21 oktober 2025  
**Python versie:** 3.11+
