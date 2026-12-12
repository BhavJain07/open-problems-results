import Formal.GHGInventories.Basic

/-!
# Certified reporting inconsistencies in UNFCCC common reporting tables

Each value is the decimal string stored in the published CRT workbook (UNFCCC submission files,
via the PRIMAP mirror; MD5 keys in the audit manifest). `_defect` states the exact rational
defect of the identity; `_certified` states that no true values within the printed rounding
intervals satisfy it, so the inconsistency is not a rounding artefact. The interval radius is
half a unit in the last printed digit, and never less than half a unit in the 15th significant
digit. Notation keys (NO, NE, NA, IE) are read as 0. Text numbers with a decimal comma
(for example `2.542,25`) are read as 2542.25 with radius 0.005.
-/

namespace GHGInventories.Findings

open GHGInventories

/-- India BTR1 2020, `Summary2!K10`: T total CO2e = sum(gas x GWP AR5).
Reported 2411849.3056446332; terms: 1 x `1732999.7274038347` (Summary2!C10), 1 x `18376.846100430896` (Summary2!D10), 1 x `464.68908857824579` (Summary2!E10), 1 x `30063.479717692819` (Summary2!F10), 1 x `9027.8549759999987` (Summary2!G10), 1 x `NA` (Summary2!H10), 1 x `8.7827415396000003E-2` (Summary2!I10), 1 x `NA` (Summary2!J10).
Defect 620916.6205306811; rounding budget 1.010550005e-08. -/
theorem f01_ind_defect :
    (2411849.3056446332 : ℚ) - ((1 : ℚ) * (1732999.7274038347 : ℚ) + (1 : ℚ) * (18376.846100430896 : ℚ) + (1 : ℚ) * (464.68908857824579 : ℚ) + (1 : ℚ) * (30063.479717692819 : ℚ) + (1 : ℚ) * (9027.8549759999987 : ℚ) + (1 : ℚ) * 0 + (1 : ℚ) * (87827415396000003 / 1000000000000000000 : ℚ) + (1 : ℚ) * 0) = (620916620530681144509997 / 1000000000000000000 : ℚ) := by norm_num

/-- No values within the printed rounding intervals satisfy the identity. -/
theorem f01_ind_certified :
    ¬ ∃ (T : ℚ) (x : Fin 8 → ℚ), |(2411849.3056446332 : ℚ) - T| ≤ (1 / 200000000 : ℚ) ∧
      (∀ i ∈ (Finset.univ : Finset (Fin 8)), |(![(1732999.7274038347 : ℚ), (18376.846100430896 : ℚ), (464.68908857824579 : ℚ), (30063.479717692819 : ℚ), (9027.8549759999987 : ℚ), 0, (87827415396000003 / 1000000000000000000 : ℚ), 0] : Fin 8 → ℚ) i - x i| ≤ (![(1 / 200000000 : ℚ), (1 / 20000000000 : ℚ), (1 / 2000000000000 : ℚ), (1 / 20000000000 : ℚ), (1 / 200000000000 : ℚ), (0 : ℚ), (1 / 20000000000000000 : ℚ), (0 : ℚ)] : Fin 8 → ℚ) i) ∧
      T = ∑ i ∈ (Finset.univ : Finset (Fin 8)), (![(1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ)] : Fin 8 → ℚ) i * x i := by
  apply certified_discrepancy
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ]
  norm_num [abs_of_nonneg, abs_of_nonpos]

/-- Paraguay BTR1 2021, `Summary2!K10`: T = sum(1,2,3,4,5,6) [TOTAL].
Reported 17953.252656773599; terms: 1 x `9239.7636855157452` (Summary2!K11), 1 x `1399.7024456747615` (Summary2!K22), 1 x `18090.748339485996` (Summary2!K31), 1 x `4699.3999999999996` (Summary2!K42), 1 x `2.542,25` (Summary2!K51), 1 x `NO` (Summary2!K57).
Defect -18018.611813902902; rounding budget 0.005000000115. -/
theorem f02_par_defect :
    (17953.252656773599 : ℚ) - ((1 : ℚ) * (9239.7636855157452 : ℚ) + (1 : ℚ) * (1399.7024456747615 : ℚ) + (1 : ℚ) * (18090.748339485996 : ℚ) + (1 : ℚ) * (4699.3999999999996 : ℚ) + (1 : ℚ) * (2542.25 : ℚ) + (1 : ℚ) * 0) = (-180186118139029033 / 10000000000000 : ℚ) := by norm_num

/-- No values within the printed rounding intervals satisfy the identity. -/
theorem f02_par_certified :
    ¬ ∃ (T : ℚ) (x : Fin 6 → ℚ), |(17953.252656773599 : ℚ) - T| ≤ (1 / 20000000000 : ℚ) ∧
      (∀ i ∈ (Finset.univ : Finset (Fin 6)), |(![(9239.7636855157452 : ℚ), (1399.7024456747615 : ℚ), (18090.748339485996 : ℚ), (4699.3999999999996 : ℚ), (2542.25 : ℚ), 0] : Fin 6 → ℚ) i - x i| ≤ (![(1 / 200000000000 : ℚ), (1 / 200000000000 : ℚ), (1 / 20000000000 : ℚ), (1 / 200000000000 : ℚ), (1 / 200 : ℚ), (0 : ℚ)] : Fin 6 → ℚ) i) ∧
      T = ∑ i ∈ (Finset.univ : Finset (Fin 6)), (![(1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ)] : Fin 6 → ℚ) i * x i := by
  apply certified_discrepancy
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ]
  norm_num [abs_of_nonneg, abs_of_nonpos]

/-- Algeria BTR1 2022, `Summary2!K10`: T total CO2e = sum(gas x GWP AR5).
Reported 228755.25260943937; terms: 1 x `181212.01344221405` (Summary2!C10), 1 x `43159.202611287794` (Summary2!D10), 1 x `4158.082900262135` (Summary2!E10), 1 x `127.17225840903001` (Summary2!F10), 1 x `NE,NO` (Summary2!G10), 1 x `NE,NO` (Summary2!H10), 1 x `166.287877133` (Summary2!I10), 1 x `NE,NO` (Summary2!J10).
Defect -67.50647986663901; rounding budget 1.5555e-09. -/
theorem f03_alg_defect :
    (228755.25260943937 : ℚ) - ((1 : ℚ) * (181212.01344221405 : ℚ) + (1 : ℚ) * (43159.202611287794 : ℚ) + (1 : ℚ) * (4158.082900262135 : ℚ) + (1 : ℚ) * (127.17225840903001 : ℚ) + (1 : ℚ) * 0 + (1 : ℚ) * 0 + (1 : ℚ) * (166.287877133 : ℚ) + (1 : ℚ) * 0) = (-6750647986663901 / 100000000000000 : ℚ) := by norm_num

/-- No values within the printed rounding intervals satisfy the identity. -/
theorem f03_alg_certified :
    ¬ ∃ (T : ℚ) (x : Fin 8 → ℚ), |(228755.25260943937 : ℚ) - T| ≤ (1 / 2000000000 : ℚ) ∧
      (∀ i ∈ (Finset.univ : Finset (Fin 8)), |(![(181212.01344221405 : ℚ), (43159.202611287794 : ℚ), (4158.082900262135 : ℚ), (127.17225840903001 : ℚ), 0, 0, (166.287877133 : ℚ), 0] : Fin 8 → ℚ) i - x i| ≤ (![(1 / 2000000000 : ℚ), (1 / 20000000000 : ℚ), (1 / 200000000000 : ℚ), (1 / 2000000000000 : ℚ), (0 : ℚ), (0 : ℚ), (1 / 2000000000 : ℚ), (0 : ℚ)] : Fin 8 → ℚ) i) ∧
      T = ∑ i ∈ (Finset.univ : Finset (Fin 8)), (![(1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ)] : Fin 8 → ℚ) i * x i := by
  apply certified_discrepancy
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ]
  norm_num [abs_of_nonneg, abs_of_nonpos]

/-- Kenya BTR1 1990, `Table3!J12`: 3.A.1 total CO2e = sum(gas x GWP AR5).
Reported 10117.712061429822; terms: 28 x `357.37463` (Table3!D12).
Defect 111.222421429822; rounding budget 0.00014000005. -/
theorem f04_ken_defect :
    (10117.712061429822 : ℚ) - ((28 : ℚ) * (357.37463 : ℚ)) = (55611210714911 / 500000000000 : ℚ) := by norm_num

/-- No values within the printed rounding intervals satisfy the identity. -/
theorem f04_ken_certified :
    ¬ ∃ (T : ℚ) (x : Fin 1 → ℚ), |(10117.712061429822 : ℚ) - T| ≤ (1 / 20000000000 : ℚ) ∧
      (∀ i ∈ (Finset.univ : Finset (Fin 1)), |(![(357.37463 : ℚ)] : Fin 1 → ℚ) i - x i| ≤ (![(1 / 200000 : ℚ)] : Fin 1 → ℚ) i) ∧
      T = ∑ i ∈ (Finset.univ : Finset (Fin 1)), (![(28 : ℚ)] : Fin 1 → ℚ) i * x i := by
  apply certified_discrepancy
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ]
  norm_num [abs_of_nonneg, abs_of_nonpos]

/-- United States of America BTR1 2022, `Table3!J12`: 3.A.1 total CO2e = sum(gas x GWP AR5).
Reported 198484.66422464972; terms: 28 x `6639.27939375693` (Table3!D12).
Defect 12584.84119945568; rounding budget 6.4e-10. -/
theorem f05_uni_defect :
    (198484.66422464972 : ℚ) - ((28 : ℚ) * (6639.27939375693 : ℚ)) = (39327628748299 / 3125000000 : ℚ) := by norm_num

/-- No values within the printed rounding intervals satisfy the identity. -/
theorem f05_uni_certified :
    ¬ ∃ (T : ℚ) (x : Fin 1 → ℚ), |(198484.66422464972 : ℚ) - T| ≤ (1 / 2000000000 : ℚ) ∧
      (∀ i ∈ (Finset.univ : Finset (Fin 1)), |(![(6639.27939375693 : ℚ)] : Fin 1 → ℚ) i - x i| ≤ (![(1 / 200000000000 : ℚ)] : Fin 1 → ℚ) i) ∧
      T = ∑ i ∈ (Finset.univ : Finset (Fin 1)), (![(28 : ℚ)] : Fin 1 → ℚ) i * x i := by
  apply certified_discrepancy
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ]
  norm_num [abs_of_nonneg, abs_of_nonpos]

/-- Ecuador BTR1 2012, `Summary1!O44`: 4.B TOTAL: Summary1 = Table4.
Reported 38781.252410000001; terms: 1 x `387812524618043` (Table4!I14).
Defect -387812524579261.75; rounding budget 0.50000000005. -/
theorem f06_ecu_defect :
    (38781.252410000001 : ℚ) - ((1 : ℚ) * (387812524618043 : ℚ)) = (-387812524579261747589999999 / 1000000000000 : ℚ) := by norm_num

/-- No values within the printed rounding intervals satisfy the identity. -/
theorem f06_ecu_certified :
    ¬ ∃ (T : ℚ) (x : Fin 1 → ℚ), |(38781.252410000001 : ℚ) - T| ≤ (1 / 20000000000 : ℚ) ∧
      (∀ i ∈ (Finset.univ : Finset (Fin 1)), |(![(387812524618043 : ℚ)] : Fin 1 → ℚ) i - x i| ≤ (![(1 / 2 : ℚ)] : Fin 1 → ℚ) i) ∧
      T = ∑ i ∈ (Finset.univ : Finset (Fin 1)), (![(1 : ℚ)] : Fin 1 → ℚ) i * x i := by
  apply certified_discrepancy
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ]
  norm_num [abs_of_nonneg, abs_of_nonpos]

/-- Israel BTR1 2008, `Summary2!I10`: T SF6: Summary2 = 23500 x Summary1.
Reported 1088.1473295938254; terms: 23500 x `1088.1473295938254` (Summary1!I10).
Defect -25570374.0981253; rounding budget 1.17505e-07. -/
theorem f07_isr_defect :
    (1088.1473295938254 : ℚ) - ((23500 : ℚ) * (1088.1473295938254 : ℚ)) = (-127851870490626515373 / 5000000000000 : ℚ) := by norm_num

/-- No values within the printed rounding intervals satisfy the identity. -/
theorem f07_isr_certified :
    ¬ ∃ (T : ℚ) (x : Fin 1 → ℚ), |(1088.1473295938254 : ℚ) - T| ≤ (1 / 200000000000 : ℚ) ∧
      (∀ i ∈ (Finset.univ : Finset (Fin 1)), |(![(1088.1473295938254 : ℚ)] : Fin 1 → ℚ) i - x i| ≤ (![(1 / 200000000000 : ℚ)] : Fin 1 → ℚ) i) ∧
      T = ∑ i ∈ (Finset.univ : Finset (Fin 1)), (![(23500 : ℚ)] : Fin 1 → ℚ) i * x i := by
  apply certified_discrepancy
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ]
  norm_num [abs_of_nonneg, abs_of_nonpos]

/-- Sweden CRT2026 2015, `Table1!C16`: 1.A.2 = sum(1.A.2.a,1.A.2.b,1.A.2.c,1.A.2.d,1.A.2.e,1.A.2.f,1.A.2.g) [CO2].
Reported 6754.031337335015; terms: 1 x `1585.075243598685` (Table1!C17), 1 x `88.2772806866336` (Table1!C18), 1 x `458.244441463886` (Table1!C19), 1 x `603.6206873837513` (Table1!C20), 1 x `368.354165015367` (Table1!C21), 1 x `1285.703523802593` (Table1!C22), 1 x `1749.6471969406643` (Table1!C23).
Defect 615.1087984434348; rounding budget 2.155e-11. -/
theorem f08_swe_defect :
    (6754.031337335015 : ℚ) - ((1 : ℚ) * (1585.075243598685 : ℚ) + (1 : ℚ) * (88.2772806866336 : ℚ) + (1 : ℚ) * (458.244441463886 : ℚ) + (1 : ℚ) * (603.6206873837513 : ℚ) + (1 : ℚ) * (368.354165015367 : ℚ) + (1 : ℚ) * (1285.703523802593 : ℚ) + (1 : ℚ) * (1749.6471969406643 : ℚ)) = (1537771996108587 / 2500000000000 : ℚ) := by norm_num

/-- No values within the printed rounding intervals satisfy the identity. -/
theorem f08_swe_certified :
    ¬ ∃ (T : ℚ) (x : Fin 7 → ℚ), |(6754.031337335015 : ℚ) - T| ≤ (1 / 200000000000 : ℚ) ∧
      (∀ i ∈ (Finset.univ : Finset (Fin 7)), |(![(1585.075243598685 : ℚ), (88.2772806866336 : ℚ), (458.244441463886 : ℚ), (603.6206873837513 : ℚ), (368.354165015367 : ℚ), (1285.703523802593 : ℚ), (1749.6471969406643 : ℚ)] : Fin 7 → ℚ) i - x i| ≤ (![(1 / 200000000000 : ℚ), (1 / 20000000000000 : ℚ), (1 / 2000000000000 : ℚ), (1 / 2000000000000 : ℚ), (1 / 2000000000000 : ℚ), (1 / 200000000000 : ℚ), (1 / 200000000000 : ℚ)] : Fin 7 → ℚ) i) ∧
      T = ∑ i ∈ (Finset.univ : Finset (Fin 7)), (![(1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ)] : Fin 7 → ℚ) i * x i := by
  apply certified_discrepancy
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ]
  norm_num [abs_of_nonneg, abs_of_nonpos]

/-- United States of America BTR1 1996, `Table2(I)!F47`: 2.F.2 = sum(2.F.2.a,2.F.2.b) [HFC].
Reported 29.328000000000003; terms: 1 x `IE,NA` (Table2(I)!F63), 1 x `IE,NA` (Table2(I)!F64).
Defect 29.328000000000003; rounding budget 5e-14. -/
theorem f09_uni_defect :
    (29.328000000000003 : ℚ) - ((1 : ℚ) * 0 + (1 : ℚ) * 0) = (29328000000000003 / 1000000000000000 : ℚ) := by norm_num

/-- No values within the printed rounding intervals satisfy the identity. -/
theorem f09_uni_certified :
    ¬ ∃ (T : ℚ) (x : Fin 2 → ℚ), |(29.328000000000003 : ℚ) - T| ≤ (1 / 20000000000000 : ℚ) ∧
      (∀ i ∈ (Finset.univ : Finset (Fin 2)), |(![0, 0] : Fin 2 → ℚ) i - x i| ≤ (![(0 : ℚ), (0 : ℚ)] : Fin 2 → ℚ) i) ∧
      T = ∑ i ∈ (Finset.univ : Finset (Fin 2)), (![(1 : ℚ), (1 : ℚ)] : Fin 2 → ℚ) i * x i := by
  apply certified_discrepancy
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ]
  norm_num [abs_of_nonneg, abs_of_nonpos]

/-- Mexico BTR1 1990, `Table1!J10`: 1 total CO2e = sum(gas x GWP AR5).
Reported 295893.732656366; terms: 1 x `277798.17809638` (Table1!C10), 28 x `562.674243162` (Table1!D10), 265 x `8.841688330000002` (Table1!E10).
Defect -2.37165600000053; rounding budget 1.9501325e-08. -/
theorem f10_mex_defect :
    (295893.732656366 : ℚ) - ((1 : ℚ) * (277798.17809638 : ℚ) + (28 : ℚ) * (562.674243162 : ℚ) + (265 : ℚ) * (8.841688330000002 : ℚ)) = (-237165600000053 / 100000000000000 : ℚ) := by norm_num

/-- No values within the printed rounding intervals satisfy the identity. -/
theorem f10_mex_certified :
    ¬ ∃ (T : ℚ) (x : Fin 3 → ℚ), |(295893.732656366 : ℚ) - T| ≤ (1 / 2000000000 : ℚ) ∧
      (∀ i ∈ (Finset.univ : Finset (Fin 3)), |(![(277798.17809638 : ℚ), (562.674243162 : ℚ), (8.841688330000002 : ℚ)] : Fin 3 → ℚ) i - x i| ≤ (![(1 / 200000000 : ℚ), (1 / 2000000000 : ℚ), (1 / 200000000000000 : ℚ)] : Fin 3 → ℚ) i) ∧
      T = ∑ i ∈ (Finset.univ : Finset (Fin 3)), (![(1 : ℚ), (28 : ℚ), (265 : ℚ)] : Fin 3 → ℚ) i * x i := by
  apply certified_discrepancy
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ]
  norm_num [abs_of_nonneg, abs_of_nonpos]

/-- Poland CRT2026 2024, `Table4!E10`: 4 = sum(4.A,4.B,4.C,4.D,4.E,4.F,4.G,4.H) [N2O].
Reported 11.296411823296836; terms: 1 x `0.5686960596715197` (Table4!E11), 1 x `0.11161491241257618` (Table4!E14), 1 x `0.0022003488` (Table4!E17), 1 x `0.021719792285714287` (Table4!E20), 1 x `8.371032275555848` (Table4!E23), 1 x `NO` (Table4!E26), 1 x `NA` (Table4!E30).
Defect 2.221148434571178; rounding budget 5.005605e-11. -/
theorem f11_pol_defect :
    (11.296411823296836 : ℚ) - ((1 : ℚ) * (0.5686960596715197 : ℚ) + (1 : ℚ) * (0.11161491241257618 : ℚ) + (1 : ℚ) * (0.0022003488 : ℚ) + (1 : ℚ) * (0.021719792285714287 : ℚ) + (1 : ℚ) * (8.371032275555848 : ℚ) + (1 : ℚ) * 0 + (1 : ℚ) * 0) = (2221148434571177833 / 1000000000000000000 : ℚ) := by norm_num

/-- No values within the printed rounding intervals satisfy the identity. -/
theorem f11_pol_certified :
    ¬ ∃ (T : ℚ) (x : Fin 7 → ℚ), |(11.296411823296836 : ℚ) - T| ≤ (1 / 20000000000000 : ℚ) ∧
      (∀ i ∈ (Finset.univ : Finset (Fin 7)), |(![(0.5686960596715197 : ℚ), (0.11161491241257618 : ℚ), (0.0022003488 : ℚ), (0.021719792285714287 : ℚ), (8.371032275555848 : ℚ), 0, 0] : Fin 7 → ℚ) i - x i| ≤ (![(1 / 2000000000000000 : ℚ), (1 / 2000000000000000 : ℚ), (1 / 20000000000 : ℚ), (1 / 20000000000000000 : ℚ), (1 / 200000000000000 : ℚ), (0 : ℚ), (0 : ℚ)] : Fin 7 → ℚ) i) ∧
      T = ∑ i ∈ (Finset.univ : Finset (Fin 7)), (![(1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ)] : Fin 7 → ℚ) i * x i := by
  apply certified_discrepancy
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ]
  norm_num [abs_of_nonneg, abs_of_nonpos]

/-- European Union (EU) CRT2026 2015, `Table1!C16`: 1.A.2 = sum(1.A.2.a,1.A.2.b,1.A.2.c,1.A.2.d,1.A.2.e,1.A.2.f,1.A.2.g) [CO2].
Reported 413185.09838212951; terms: 1 x `84907.282495353196` (Table1!C17), 1 x `7982.3456485550778` (Table1!C18), 1 x `56387.15633222754` (Table1!C19), 1 x `22640.75990970304` (Table1!C20), 1 x `34555.752431565787` (Table1!C21), 1 x `83439.455172664078` (Table1!C22), 1 x `122657.2375936173` (Table1!C23).
Defect 615.1087984434912; rounding budget 1.255e-09. -/
theorem f12_eur_defect :
    (413185.09838212951 : ℚ) - ((1 : ℚ) * (84907.282495353196 : ℚ) + (1 : ℚ) * (7982.3456485550778 : ℚ) + (1 : ℚ) * (56387.15633222754 : ℚ) + (1 : ℚ) * (22640.75990970304 : ℚ) + (1 : ℚ) * (34555.752431565787 : ℚ) + (1 : ℚ) * (83439.455172664078 : ℚ) + (1 : ℚ) * (122657.2375936173 : ℚ)) = (192221499513591 / 312500000000 : ℚ) := by norm_num

/-- No values within the printed rounding intervals satisfy the identity. -/
theorem f12_eur_certified :
    ¬ ∃ (T : ℚ) (x : Fin 7 → ℚ), |(413185.09838212951 : ℚ) - T| ≤ (1 / 2000000000 : ℚ) ∧
      (∀ i ∈ (Finset.univ : Finset (Fin 7)), |(![(84907.282495353196 : ℚ), (7982.3456485550778 : ℚ), (56387.15633222754 : ℚ), (22640.75990970304 : ℚ), (34555.752431565787 : ℚ), (83439.455172664078 : ℚ), (122657.2375936173 : ℚ)] : Fin 7 → ℚ) i - x i| ≤ (![(1 / 20000000000 : ℚ), (1 / 200000000000 : ℚ), (1 / 20000000000 : ℚ), (1 / 20000000000 : ℚ), (1 / 20000000000 : ℚ), (1 / 20000000000 : ℚ), (1 / 2000000000 : ℚ)] : Fin 7 → ℚ) i) ∧
      T = ∑ i ∈ (Finset.univ : Finset (Fin 7)), (![(1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1 : ℚ)] : Fin 7 → ℚ) i * x i := by
  apply certified_discrepancy
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ]
  norm_num [abs_of_nonneg, abs_of_nonpos]

end GHGInventories.Findings
