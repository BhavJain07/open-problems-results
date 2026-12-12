import Formal.GHGInventories.Basic

/-!
# Exact diagnoses of the largest reporting inconsistencies

The `Findings` file certifies that the published cells violate the reporting identities.
This file records, as exact rational statements about the same stored decimal strings,
*what the cells do satisfy instead*. Each statement explains how the inconsistency arises.
All values are the exact decimal strings stored in the published CRT workbooks.
-/

namespace GHGInventories.Diagnostics

/-! ## India, BTR1, inventory year 2020, `Summary2` row 10 (national total) -/

/-- The CH4, N2O and SF6 cells of the CO2-equivalent summary hold the same strings as the
mass summary (`Summary1`), but the total `K10` equals the AR5-weighted sum of those masses,
to within 10⁻⁶ kt. So the total is computed correctly from masses, while the gas cells are
masses and not CO2e. -/
theorem india_2020_total_is_gwp_weighted :
    |(2411849.3056446332 : ℚ) - ((1732999.7274038347 : ℚ) + 28 * (18376.846100430896 : ℚ)
        + 265 * (464.68908857824579 : ℚ) + (30063.479717692819 : ℚ) + (9027.8549759999987 : ℚ)
        + 23500 * (8.7827415396000003E-2 : ℚ))| < 1 / 10 ^ 6 := by
  norm_num [abs_lt]

/-- The plain sum of the printed gas cells falls short of `K10` by more than 620 Mt CO2e. -/
theorem india_2020_plain_sum_gap :
    (2411849.3056446332 : ℚ) - ((1732999.7274038347 : ℚ) + (18376.846100430896 : ℚ)
        + (464.68908857824579 : ℚ) + (30063.479717692819 : ℚ) + (9027.8549759999987 : ℚ)
        + (8.7827415396000003E-2 : ℚ)) > 620916 := by
  norm_num

/-! ## Paraguay, BTR1, 2021, `Summary2` row 10 against the same sheet's footer row 72 -/

/-- The national total row `K10` is the plain sum of its own gas cells (row 10). -/
theorem paraguay_2021_row10_is_gas_sum :
    |(17953.252656773599 : ℚ) - ((13369.77695023962 : ℚ) + (3430.6649863884099 : ℚ)
        + (403.24635265719803 : ℚ) + (725.17136748840744 : ℚ) + (24.393000000000001 : ℚ))|
      < 1 / 10 ^ 9 := by
  norm_num [abs_lt]

/-- The sector rows (with the waste total stored as the text `2.542,25`) sum to the footer
"Total CO2 equivalent emissions with LULUCF" `K72` to within 0.05 kt. -/
theorem paraguay_2021_sectors_match_footer :
    |((9239.7636855157452 : ℚ) + 1399.7024456747615 + 18090.748339485996 + 4699.3999999999996
        + 2542.25) - 35971.821002723154| < 5 / 100 := by
  norm_num [abs_lt]

/-- The national total row is short of the footer total by more than 18 Mt CO2e, which is more
than 99 per cent of the agriculture sector total `K31`. -/
theorem paraguay_2021_gap :
    (35971.821002723154 : ℚ) - 17953.252656773599 > 18018 ∧
      (35971.821002723154 - 17953.252656773599 : ℚ) > 99 / 100 * 18090.748339485996 := by
  norm_num

/-- The CH4 cell of row 10 is exactly energy + IPPU + waste CH4: agriculture CH4 (the text
cell `14.665,06`, i.e. 14 665.06 kt CO2e) is left out. -/
theorem paraguay_2021_ch4_omits_agriculture :
    |(3430.6649863884099 : ℚ) - ((917.06139229420705 : ℚ) + (2.5001141200000001 : ℚ) + 2511.10)|
      < 1 / 100 := by
  norm_num [abs_lt]

/-! ## Template pattern P1: `Table3` row 12 (3.A.1 Cattle), total CO2e column J -/

/-- Kenya, BTR1, 1990: `J12 = 28 · D12 + 265 · E20`, where `E20` is the N2O of 3.B.1
(cattle manure management), not of 3.A.1. -/
theorem kenya_1990_p1 :
    |(10117.712061429822 : ℚ) - (28 * (357.37463 : ℚ) + 265 * (0.419707250678571 : ℚ))|
      < 1 / 10 ^ 9 := by
  norm_num [abs_lt]

/-- The total exceeds the CH4-only CO2e of the row by more than 111 kt. -/
theorem kenya_1990_p1_gap :
    (10117.712061429822 : ℚ) - 28 * (357.37463 : ℚ) > 111 := by norm_num

/-- The two subcategories (dairy, non-dairy) of `J12` sum exactly to `28 · D12`. -/
theorem kenya_1990_children :
    (3808.02352 : ℚ) + (6198.46612 : ℚ) = 28 * (357.37463 : ℚ) := by norm_num

/-- United States, BTR1, 2022: the same pattern. -/
theorem usa_2022_p1 :
    |(198484.66422464972 : ℚ) - (28 * (6639.27939375693 : ℚ) + 265 * (47.48996679039879 : ℚ))|
      < 1 / 10 ^ 9 := by
  norm_num [abs_lt]

theorem usa_2022_p1_gap :
    (198484.66422464972 : ℚ) - 28 * (6639.27939375693 : ℚ) > 12584 := by norm_num

/-! ## Template pattern P3: `Table3` row 30 (3.D.1 direct N2O from managed soils), China, BTR1, 2021 -/

/-- The row total `J30` is exactly `265 · (N2O(3.D.1.a) + N2O(3.D.1.b))`. -/
theorem china_2021_p3 :
    (118655.64263 : ℚ) = 265 * ((340.310205 : ℚ) + (107.446937 : ℚ)) := by norm_num

/-- The five subcategory totals (3.D.1.a–e) sum to `265 · N2O(3.D.1)` up to 10⁻¹³ kt. -/
theorem china_2021_p3_children :
    |((90182.204325 : ℚ) + 28473.438305 + 9130.454955 + 23604.13247 + 1548.5126599999999)
      - 265 * (577.127331 : ℚ)| ≤ 1 / 10 ^ 13 := by
  norm_num [abs_le]

/-- So the row total understates the row's own CO2e by more than 34.28 Mt. -/
theorem china_2021_p3_gap :
    265 * (577.127331 : ℚ) - 118655.64263 > 34283 := by norm_num

/-! ## Algeria, BTR1, 2022, `Summary2` row 31 (sector 3) -/

/-- The sector total `K31` equals CH4 + N2O CO2e only; the CO2 cell `C31` (urea application)
is omitted, so the national total omits 67.47 kt CO2. -/
theorem algeria_2022_sector3_omits_co2 :
    |(9539.643439224885 : ℚ) - ((7051.184517223658 : ℚ) + (2488.458922001226 : ℚ))|
      < 1 / 10 ^ 11 := by
  norm_num [abs_lt]

theorem algeria_2022_co2_cell : (67.46666666666665 : ℚ) > 67 := by norm_num

/-! ## Ecuador, BTR1, 2012, `Table4` row 14 vs `Summary1` -/

/-- `Table4!I14` divided by 10¹⁰ agrees with the corresponding `Summary1!O44` to 10⁻⁴ kt:
a decimal shift of ten places. -/
theorem ecuador_2012_decimal_shift :
    |(387812524618043 : ℚ) / 10 ^ 10 - (38781.252410000001 : ℚ)| < 1 / 10 ^ 4 := by
  norm_num [abs_lt]

/-! ## Israel, BTR1, 2008: SF6 mass cell equals the CO2e cell -/

/-- `Summary1!I10` (SF6, kt) and `Summary2!I10` (SF6, kt CO2e) hold the same string. If the
CO2e cell is correct, the true mass is the stored value divided by 23 500. -/
theorem israel_2008_sf6 :
    (1088.1473295938254 : ℚ) ≠ 23500 * (1088.1473295938254 : ℚ) := by norm_num

/-- Read as a mass, the 2008 cell (1 088 kt SF6) would be more than 100 times the global SF6
emission rate of about 9 kt per year (atmospheric inversion estimate for 2018), and would
be 25.57 Gt CO2e. -/
theorem israel_2008_sf6_mass_reading :
    (1088.1473295938254 : ℚ) > 100 * 9.04 ∧ 23500 * (1088.1473295938254 : ℚ) > 25570000 := by
  norm_num

/-- Even the smallest of the fifteen affected years (2012, 79.24) exceeds the global rate
eight-fold when read as a mass. -/
theorem israel_2012_sf6_mass_reading : (79.240569028542851 : ℚ) > 8 * 9.04 := by norm_num

/-! ## Reference approach against sectoral approach (`Table1.A(c)` row 15) -/

/-- Estonia, CRT2026, 2024: the RA exceeds the SA by more than 46 per cent. -/
theorem estonia_2024_ra_sa :
    ((11729.880720272151 : ℚ) - 8000.557018058062) / 8000.557018058062 > 46 / 100 := by
  norm_num

/-- United States, BTR1, 2022: the RA is below the SA by more than 51 per cent. -/
theorem usa_2022_ra_sa :
    ((2351461.036958573 : ℚ) - 4814568.283035363) / 4814568.283035363 < -51 / 100 := by
  norm_num

end GHGInventories.Diagnostics
