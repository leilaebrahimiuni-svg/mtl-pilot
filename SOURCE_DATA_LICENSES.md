# Source-data provenance and licence register

Audit date: 2 December 2026

This register separates the repository's MIT-licensed code from third-party publisher
materials. It is a provenance note, not legal advice. The source PDFs, spreadsheets and
supplementary DOCX files must remain byte-for-byte unchanged if redistributed.

## Publisher records

| Dataset | Source and supplementary file | Article-level licence evidence | Repository handling |
|---|---|---|---|
| Migration proxy | Vaferi et al. (2025), DOI: https://doi.org/10.1038/s41598-025-92459-x; SI: `41598_2025_92459_MOESM1_ESM.pdf` | The Nature article page links this PDF as its electronic supplementary material and states CC BY-NC-ND 4.0. The notice permits non-commercial sharing of unadapted material with attribution and a licence link; it excludes adapted material and flags possible third-party exclusions. | Source SI may be retained only as an unchanged, attributed copy for non-commercial research access. Check any file-level or third-party notice before downstream reuse. |
| Cytotoxicity proxy | Park et al. (2025), DOI: https://doi.org/10.1021/acsnanoscienceau.5c00035; SI: `ng5c00035_si_002.xlsx` | The ACS article record identifies CC BY-NC-ND 4.0 and lists the supplementary XLSX as supporting information. ACS author information confirms that the journal's open-access research articles use CC BY or CC BY-NC-ND; the specific article record supplies the subtype. | Source SI may be retained only as an unchanged, attributed copy for non-commercial research access. Confirm any file-level or third-party notice before downstream reuse. |
| Antimicrobial proxy | Dechakupt et al. (2026), DOI: https://doi.org/10.1016/j.bbiosy.2026.100132; SI: `1-s2.0-S2666534426000061-mmc1.docx` | The article PDF states CC BY-NC-ND 4.0. The article's Data Availability statement says the data are provided in supplementary materials. The individual DOCX's embedded notice has not been separately inspected in this audit. | Treat the DOCX as conditionally covered by the article licence, not independently cleared. Keep unchanged and attributed only; verify any file-specific notice and third-party exclusions before placing it in a DOI archive. |

## Conditions and boundaries

1. The MIT licence in `LICENSE` applies only to project-authored code and documentation.
2. CC BY-NC-ND 4.0 permits non-commercial sharing of the licensed work in unadapted form with appropriate attribution and a link to the licence. It does not permit distributing adapted material. Any commercial use requires separate permission.
3. Supplementary files are linked by the article records. The repository retains them unmodified; no publisher PDF, XLSX or DOCX is edited or repackaged.
4. The parser-generated CSV tables are derived extracts and are ignored by Git (`data/*.csv`). They are not committed as public datasets or included in the planned DOI archive. Users should obtain source SI from the publisher links and run the parsers locally.
5. The sensitivity-runner outputs should contain predictions, metrics, row indices and hashed group identifiers, not copies of source target values or raw group labels. Inspect every artifact before public release.
6. The proposed DOI archive should contain only project-authored code, protocol documentation, environment manifests, checksums, aggregate statistical summaries and appropriately reviewed model outputs. Do not include publisher source files or extracted CSV tables unless a separate legal review confirms that the specific file and intended distribution are permitted.
7. The source files are currently tracked in the public Git repository. Deleting them in a later commit would not remove them from Git history. A history rewrite/purge is a separate operation and is not performed here.

## Attribution templates

- Vaferi, B. et al. (2025). *Prediction of the packaging chemical migration into food and water by cutting-edge machine learning techniques*. Scientific Reports 15, 7806. https://doi.org/10.1038/s41598-025-92459-x. CC BY-NC-ND 4.0.
- Park, J. et al. (2025). *NanoToxRadar: A Multitarget Nano-QSAR Model for Predicting the Cytotoxicity Values of Multicomponent Nanoparticles*. ACS Nanoscience Au 5(5), 344–352. https://doi.org/10.1021/acsnanoscienceau.5c00035. CC BY-NC-ND 4.0.
- Dechakupt, T. et al. (2026). *Zone of inhibition prediction in silver nanoparticle antimicrobial activity via physics-guided liquid state machine*. Biomaterials and Biosystems 21, 100132. https://doi.org/10.1016/j.bbiosy.2026.100132. CC BY-NC-ND 4.0 (article PDF notice; SI-specific notice pending verification).

## Official publisher records consulted

- Nature article and SI link: https://www.nature.com/articles/s41598-025-92459-x
- ACS article and SI listing: https://pubs.acs.org/doi/10.1021/acsnanoscienceau.5c00035
- ACS author guidance on Supporting Information and open-access licences: https://researcher-resources.acs.org/publish/author_guidelines?coden=anaccx
- Dechakupt article page: https://www.sciencedirect.com/science/article/pii/S2666534426000061
- Dechakupt article PDF record: https://pmc.ncbi.nlm.nih.gov/articles/PMC12969643/pdf/
