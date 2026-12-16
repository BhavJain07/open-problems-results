These are the places where a NIST-JANAF table, as published online at janaf.nist.gov (all 1,795 tables, downloaded December 2026), disagrees with itself or with the reference-element tables it depends on. A value is listed only if no choice of true values that round to the printed digits can satisfy the relation. Rounding alone never explains an entry.

The relations used are the ones built into the tables:

1. In each row, −[G−H(Tr)]/T = S − 1000·[H−H(Tr)]/T.
2. In each row, log Kf = −1000·ΔfG / (R·T·ln 10). Any R between 8.3142 and 8.3146 J/(K·mol) is allowed.
3. Between consecutive rows T1 < T2: T1·(S2 − S1) ≤ 1000·(H2 − H1) ≤ T2·(S2 − S1). This holds whenever Cp ≥ 0 and latent heats are not negative.
4. The formation columns ΔfH and ΔfG of a species must follow from its own H, S and the H, S of its reference elements at the same temperature.

janaf_web_sign_rows.csv lists the rows in item A. janaf_discrepancies_2026-12.csv lists every failed check (3,925), including those caused by the sign loss in item A; it does not include 46 mismatches between (cr,l) composite tables and their single-phase tables.

# A. Minus signs dropped in the online tables (472 rows in 457 tables)

In the online .txt and .html tables, the first row after each phase-transition line or "FUGACITY = 1 bar" line has its ΔfH, ΔfG and log Kf columns separated by spaces instead of tabs, and the minus signs in those columns are missing. Examples, checked against the printed 4th edition:

- AlBr3(cr), 400 K: the web gives ΔfH 554.791 and ΔfG 471.592; the book gives −554.791 and −471.592.
- Al(cr,l), 2800 K: the web gives ΔfH 293.901 and log Kf 0.018; the book gives −293.901 and −0.018.

Restoring the signs, using the neighbouring rows and relation 2, removes 469 of the 472 log Kf inconsistencies. janaf_web_sign_rows.csv gives each row with the web values and the restored values. The printed book appears correct here. Anyone who reads the tables from the website by program gets the wrong sign in these rows.

# B. Three online tables differ from the printed book

The online tables for HBO2(cr) (B-049), NaAlCl4(cr) (Al-030) and K2B8O13(l) (B-133) do not match the book pages, and the online versions fail relations 1 and 4. For example, online HBO2(cr) has ΔfG(298.15 K) = −486.201 kJ/mol. The book has −734.994, which is what ΔfH − T·ΔfS gives. Online NaAlCl4(cr) has −996.454; the book has −1041.574.

# C. Errors that are also in the printed book (checked on the page images)

- Hf(ref), Hf(cr) and Hf(cr,l), 100 K and 200 K: −[G−H(Tr)]/T is printed as −65.394 and −45.871. Both must be positive; relation 1 requires +65.393 at 100 K.
- S3(g) to S7(g), 298.15 K: −[G−H(Tr)]/T differs from S (S3: 304.899 against S = 269.517). At Tr the two must be equal.
- K2B4O7(l), 1900 K: S is printed as 888.108. Relation 1, both neighbouring rows and the (cr,l) table all give 889.108.
- N2+(g), 200 K: the row repeats the 298.15 K values of Cp and S.
- NaAlO2(cr): H(298.15) − H(0) = 23.794 kJ/mol with S(298.15) = 70.400 J/(K·mol). Since H(298) − H(0) cannot exceed 298.15·S(298) = 20.99 kJ/mol when Cp ≥ 0, the two values cannot both be right.
- H2O2(g): S(200 K) = 210.632 cannot be reached from S(298.15) and H(298.15) − H(200) with Cp ≥ 0. The low-temperature rows are off by several J/(K·mol).
- Cs(g) and Cs(ref), 4400–4500 K and 5100–5200 K: relation 3 fails by 17–27 J/mol.
- HS(g): the formation columns disagree with the S reference table by an amount proportional to the number of S atoms. The printed book agrees with the web, so this is in the book itself.

# D. Probable typos not yet checked against the book

- Hf(l), 2500 K: H−H(Tr) is 66.307; relation 1 requires 63.307.
- Similar single-value inconsistencies in KBO2(l) 1220 K, Al-053, B-134, Li, NaOH(l) and Li2TiO3(l).
- K, Rb and Mn at high temperature: relation 3 fails by 4–11 J/mol.
- NH4Cl(cr), Mg(OH)2(cr), SrCl2(cr,l) and CH3SiF3(g), 0 to 100 K: H(0) is inconsistent with S(100), or is printed as "0.".
- Fe(cr), 1200 K: log Kf disagrees with ΔfG by 0.0009, beyond rounding.

# E. Formation columns computed with older reference-element data

- Chromium: in 12 compound tables (CrN, the CrOx oxides, Cr2O3, Cr2N, Cr3C2, Cr7C3, Cr23C6 and others), ΔfH from 400 K upward is off by a constant 0.1025 kJ/mol per Cr atom. That is the signature of compounds computed against an older Cr(ref) table. The current Cr(ref) appears to include the 311.5 K Néel anomaly.
- Tungsten: 22 gaseous tungsten-compound tables show small mismatches (0.002–0.05 kJ/mol) above 3600 K, near the melting point of W, which suggests the W(ref) table was revised there.
- 13 tables have large formation mismatches that grow with temperature, up to hundreds of kJ/mol: HS(g), S2O(g), H2P(g), Be4O4(g), PbCl4(g), KH(cr), CH+(g), CH3SiCl3(g), CH3SiF3(g), Hg2F2(cr), CsOH(l), Na3AlF6(l) and one ICl/B4C row.

Each entry in the CSV files can be re-checked from the printed digits with exact rational arithmetic. The code and a formal proof of each entry are at https://github.com/BhavJain07/open-problems-results.
