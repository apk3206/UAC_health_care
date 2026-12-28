# Data provenance

`raw/hhs_uac_daily.csv` is the CSV supplied for the assignment, originally named `HHS_Unaccompanied_Alien_Children_Program.csv`. It is the sole source used by this project. Line endings are normalized to LF; values and records are preserved.

The snapshot spans **12 January 2023–21 December 2025**. There are 1,170 rows, of which 450 are completely empty, leaving 720 reported dates and 355 missing dates in the complete 1,075-day calendar index.

`source_metadata.json` records the original name, content checksum, dates, and source limitations. The exact original download URL and retrieval date were not provided, so neither is invented. The unused Excel workbook is kept only in the local, Git-excluded archive.

The data contain aggregate counts, not individual case records. The repository does not assign a new license to the supplied data or claim an official HHS affiliation. The source's original redistribution terms were not supplied with the assignment.
