# Luogu's ICPC problems with Chinese titles — 2026-12-09

The judge sweep of 2026-11-14 left Luogu's copies of Nanjing 2022–2024, Jinan 2023 and the World Finals
2022/2023 unlinked: their titles are Chinese, so title matching failed. Fredrik did not want them matched by
letter alone; he asked for the samples, the input/output format and a translation of the titles to be checked too.

Luogu's statements (69 problems, P12295–P12311, P13951–P13963, P14014–P14026, P14153–P14165, P16308–P16320)
were read by a console script in Fredrik's Chrome (`_hunt/letters-2026-12-09/console/`). **72 links in 6 sets**
were added (`data/judge-links-2026-12-09-luogu.txt`; per-problem checks in
`data/judge-links-2026-12-09-luogu-checks.json`). nanjing-2024 I and L already had their Luogu links. The
problems the World Finals 2022 and 2023 shared get the link in both sets.

## How each problem was checked

1. **Samples.** Luogu's sample input and output, whitespace collapsed, against the official ones.
   - World Finals: Kattis's official sample files (`samples.zip`). Every problem with samples matched exactly
     one official problem.
   - Regionals: the official English problem-set PDF; the problem is the one under whose "Problem X." heading
     the sample stands. Four samples are split by the PDF's page layout (nanjing-2022 C, nanjing-2023 H,
     nanjing-2024 D and G) and were read by eye against the PDF: identical. nanjing-2022 F's first sample is a
     single number found everywhere; its second places it.
2. **Chinese title against the official Chinese problem set**, where we hold one (nanjing-2022, nanjing-2024,
   jinan-2023): the title stands under the same letter there. All 37 agree.
3. **Translation** of each Chinese title (tables in the project copy of this report,
   `reports/luogu-chinese-titles-2026-12-09.md`): all agree with our title. Two are free translations
   (nanjing-2024 M, jinan-2023 L); the samples and the Chinese problem set settle them.
4. **Format.** Riddle of the Sphinx is interactive and Luogu has no samples for it; Luogu's statement is the
   official English text (description and interaction section read against the PDF).

## LibreOJ: not done

LibreOJ's World Finals 2018–2025 (97 problems from 6405) could not be read: the site's data address
(api.loj.ac) now answers with a bare web-server page, so the console script was refused and the site
cannot show its problems. If it is gone, the 24 LibreOJ links added on 2026-11-14 (World Finals 2017,
CERC 2018) lead nowhere either.
