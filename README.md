# kemer-chania-absa

Python scripts, lexicons and statistical outputs for the study:

> Aktaş, T.; Cilacı Tombuş, A. Asymmetric Destination Competitiveness Across Service Dimensions: A Longitudinal Aspect-Based Sentiment Analysis of Tourist Experiences in Kemer and Chania. Manuscript submitted to *Sustainability*.

The study compares 186,831 TripAdvisor reviews (2015–2025) of accommodation establishments in Kemer (Türkiye) and Chania (Greece) using a rule- and lexicon-based aspect-based sentiment analysis (ABSA). Reviews are segmented into clauses, assigned to seven service dimensions (Staff, Price, Cleanliness, Recreation, Food & Beverage, Room Comfort, Other Features) and scored with the lexicons. The resulting sentiment scores were analysed in IBM SPSS Statistics 29.0.2 (Welch's t-test, Cohen's d, Pearson correlation).

## Repository contents

```
scripts/
  nokta_on_bolme.py          1. sentence splitting
  debug_c_13.py              2. clause segmentation (conjunctions and marks)
  alt_cumle_bolme.py         3. second-pass clause segmentation
  parcalari_birlestir.py     4. merging the part files of step 3
  boyut_atama.py             5. aspect (dimension) assignment
  kisi_birlestirme.py        6. regrouping clauses at the reviewer level
  duygu_puani_hesapla.py     7. sentiment scoring (Equations 1–4)
  kelime_zaman.py            8. word frequency analysis (qualitative findings)
lexicons/
  sozlukler.xlsx                  script-compatible lexicon file
  Data_S1_sozlukler_EN-TR.xlsx    reader version (Data S1 in the Supplementary Materials)
outputs/
  spss_output_descriptives_welch_t_tests.xlsx
  spss_output_correlations.xlsx
```

## Processing pipeline

| Step | Script | Input | Output |
|---|---|---|---|
| 1 | `nokta_on_bolme.py` | sentence-level review file | rows containing more than one sentence split into separate rows |
| 2 | `debug_c_13.py` | output of step 1 + `sozlukler.xlsx` | clauses split by conjunctions and marks (shared/separate subjects and predicates) |
| 3 | `alt_cumle_bolme.py` | output of step 2 | finer clause segmentation (e.g., shared predicates in "ve"-coordinated structures) |
| 4 | `parcalari_birlestir.py` | part files of step 3 | single merged file |
| 5 | `boyut_atama.py` | output of step 4 + `sozlukler.xlsx` | each clause assigned to one of the seven dimensions |
| 6 | `kisi_birlestirme.py` | output of step 5 | one row per reviewer; clauses of each dimension joined with " \| " |
| 7 | `duygu_puani_hesapla.py` | output of step 6 + `sozlukler.xlsx` | reviewer × dimension sentiment scores |
| 8 | `kelime_zaman.py` | reviewer-level dimension texts | word frequencies (per mille) by destination and period |

Statistical analyses were conducted in IBM SPSS Statistics 29.0.2 on the scores produced in step 7.

## Requirements

- Python 3.10
- `openpyxl`, `pandas`, `matplotlib`, `zeyrek` (Turkish morphological analyser)

```
pip install openpyxl pandas matplotlib zeyrek
```

## Usage notes

- Input and output file paths are written inside several scripts (e.g., `C:\absa\seg\...`). Change them to your own folder before running.
- `nokta_on_bolme.py`, `kisi_birlestirme.py` and `duygu_puani_hesapla.py` take file names as command-line arguments, for example:
  `python duygu_puani_hesapla.py <reviewer_level.xlsx> <sozlukler.xlsx> <output.xlsx>`
- `duygu_puani_hesapla.py` imports functions from `boyut_atama.py`; keep both files in the same folder.
- Because of the size of the dataset, step 3 was run in several parts, which were then merged with `parcalari_birlestir.py`.
- `kelime_zaman.py` is configured by hand before each run (the dimension and the word groups with their inflected forms). The saved version contains the settings of the last run (Cleanliness dimension).
- Comments in the scripts are in Turkish. They include the version history (V1, V2, ...) and the dates of the changes made during development.

## Lexicons

- `sozlukler.xlsx` is the lexicon file read by the scripts. It contains the nine lexicons described in Section 3.3 of the article (subject, predicate, adjective, quantifier, sentiment phrase, behaviour/intention, negator, scope and presence) and a "Kural" sheet. The rules are implemented within the code; the "Kural" sheet is a readable copy and is not read by the scripts.
- `Data_S1_sozlukler_EN-TR.xlsx` contains the same lexicons with sheet names and column headers in English and Turkish, a detailed rules sheet and explanatory notes. Because the sheet and column names differ, this version does not run with the scripts.

## Statistical outputs

The files in `outputs/` were exported from IBM SPSS Statistics 29.0.2:

- `spss_output_descriptives_welch_t_tests.xlsx`: descriptive statistics (including skewness and kurtosis) and Welch's t-tests with effect sizes for the overall sample, by season and by pandemic period.
- `spss_output_correlations.xlsx`: Pearson correlations between the overall sentiment score and the customer and hotel ratings.

The local file path of the SPSS data file was removed from the "Notes" tables; no other cell was changed.

## Data availability

The raw TripAdvisor review texts are not shared because of the platform's terms of use. Usernames and personal information were not collected, and all analyses were carried out at the aggregate level.

## Use of generative AI

Generative AI tools, Claude Opus 5.5 (Anthropic) and, in the early stage of coding, ChatGPT (OpenAI), were used to assist in writing and debugging the scripts. All scripts were run and checked by the first author.

## Licence

- Code (`scripts/`): MIT License (see `LICENSE`).
- Lexicons and statistical outputs (`lexicons/`, `outputs/`): Creative Commons Attribution 4.0 International (CC BY 4.0).

## Citation

If you use these materials, please cite the article above and this repository (see `CITATION.cff`). Zenodo DOI: https://doi.org/10.5281/zenodo.25660968 (v1.0.0). All versions: https://doi.org/10.5281/zenodo.25660967.

## Contact

Tuğrul Aktaş, Department of Computer Technologies, Yalova Vocational School, Yalova University, Yalova, Türkiye. E-mail: taktas@yalova.edu.tr
