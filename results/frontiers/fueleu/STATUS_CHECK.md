# STATUS_CHECK: prior art on auditing the FuelEU Maritime formulas and default tables

Checked on 2026-12-12 by web search, by the Publications Office SPARQL endpoint, and by reading
the primary documents listed below. "Not found" does not prove that nothing exists. Paywalled
journals (Elsevier, Taylor & Francis) and Google Scholar were not searched systematically. The
background literature agent stopped on a rate limit before it reported, so everything below was
checked by hand.

## Conclusion

I found **no published systematic audit** of Regulation (EU) 2023/1805 that does all of the
following:

- recomputes the Annex II defaults from stoichiometry and the cross-referenced tables;
- checks monotonicity of the Annex I/IV formulas;
- type-checks units;
- diffs all 24 language versions;
- machine-checks the results.

The nearest work is practitioner guidance (the ESSF working draft, the Commission Q&A, and
class-society notes). It explains the formulas, and in places it notices individual effects:

- energy saved by wind propulsion reduces the compliance surplus;
- every slip is treated as methane;
- combustion emissions must be deducted from RFNBO WtT values.

None of these documents states the effects as general theorems or treats them as defects.

Most of the anomalies below are small. Some are already known, and some are policy choices
rather than errors (the RFNBO multiplier, the zero WtT for OPS electricity). The work is
positioned as a **certified consolidation plus a handful of new observations**, not as the
discovery of a hidden billion-euro error.

## 1. Corrigenda and amending acts (EUR-Lex / Cellar SPARQL)

- A SPARQL query of works related to CELEX 32023R1805 returned exactly **one corrigendum**,
  `32023R1805R(01)` (2023-11-23). It is Council doc. 14357/23 (9 Nov 2023), procedure 2(b), and
  applies to the **French version only**. It makes two corrections:
  - Art. 6(4): "ne s'appliquent pas" is corrected to "s'appliquent". The French text had
    exempted, instead of covering, container and passenger ships from the OPS obligation.
  - Annex III: punctuation.
  - Source: https://www.parlament.gv.at/dokument/XXVII/EU/160903/imfname_11306718.pdf
- There are **no amendments** to Annexes I to V. The only consolidated version is
  02023R1805-20230922.
- Related acts:
  - Implementing Reg. (EU) 2024/2027 (verification) and 2024/2031 (monitoring-plan
    templates);
  - Delegated Reg. (EU) 2025/192 (accreditation of verifiers);
  - Commission communications on Member-State exemptions.
  - None of them changes a formula or a default value.
- **COM(2026) 620 final** (17 July 2026; Council docs ST 12074/26 and ADD 1). This is a proposal
  amending Reg. 2015/757 and Reg. 2023/1805 ("simplify and streamline MRV"). It would:
  - delete FuelEU Annex II and move the table into MRV Annex I;
  - add an ethane row and a wind-energy term `W`;
  - write RFNBO WtT as "E − Eu";
  - redefine 'energy used on board' in **GJ**.
  - It is pending, and it is audited here as well (RESULT.md section P).
- Positive control: our numeric 24-language diff does **not** flag the French Art. 6(4) error,
  because that error is a negation, not a number. The numeric method is blind to errors of that
  kind by design.

## 2. Commission / EMSA guidance

- **Commission Q&A on Reg. 2023/1805** (snapshot of 22 Jul 2024, mirrored by Intercargo,
  https://www.intercargo.org/wp-content/uploads/2025/03/Questions-and-Answers-on-Regulation-EU-2023_1805-...pdf):
  - Q4.3 says efficiency technologies "may have an impact in the FuelEU Compliance Balance
    calculation" but do not change intensity. It does not say that the impact can be negative.
  - Q2.5 states that the zero WtT for OPS electricity is "a policy measure".
  - Q A.2's diagram says "f_wind is calculated as P_wind/P_prop". Taken literally this is
    wrong: f_wind is the reward factor, a function of that ratio (RESULT.md M6).
  - It gives no rule for P_wind/P_prop below 0.05 or between table points.
- **ESSF SAPS WS1, "FuelEU calculation methodologies"** (working draft, May 2025, 115 pp., "not
  approved by ... the European Commission"),
  https://www.intercargo.org/wp-content/uploads/2025/05/2025-May-ESSF-SAPS-WS1-FuelEU-calculation-methodologies.pdf
  - It is the closest prior art. It:
    - reads f_wind as a **step function** (1 below 0.05; 0.99 on [0.05, 0.1); 0.97 on
      [0.1, 0.15); 0.95 from 0.15). That rule is not in Annex I.
    - quotes the Annex I sentence about multiplying Equation (1) by the reward factor, and
      applies f_wind once.
    - notes that "all slip emissions are considered to be methane".
    - lists FuelEU GWPs as 25/298 (AR4, via RED Annex V).
    - notes that biomethane may have negative WtW intensity.
    - in its wind examples, notes that "the reduction in yearly fuel consumption has a negative
      effect on the amount of compliance surplus". This is prior art for our M2/M5.
    - says that combustion emissions must be deducted from RFNBO WtT "to avoid double
      counting".
  - Its OPS/zero-emission-technology examples hold the energy demand fixed ("the same energy
    demand ... as in the base case"). As a result, the OPS effect in our M1 does not appear in
    them.
  - It cites EMSA MRV guidance no. 1, §7.4.2: when a default slip coefficient is missing, use
    zero.
- EMSA FuelEU page and THETIS-MRV FAQ (https://www.emsa.europa.eu/reducing-emissions/fuel-eu-maritime-regulation.html):
  I found no formula errata.

## 3. Class societies and consultancies

- ABS, DNV, LR and BV publish FuelEU explainers and calculators. Examples:
  - https://ww2.eagle.org/en/rules-and-resources/regulatory-updates/fueleu-maritime.html
  - https://www.dnv.com/maritime/insights/topics/fueleu-maritime/
  - DNV's FAQ gives the penalty as roughly EUR 58.54/GJ.
- ABS's FuelEU page tabulates the IMO 2024 LCA slip defaults (LNG Otto MS 3.5%).
- I found no class-society document that reports an error in Annex I/II, a units problem, or a
  language-version divergence.

## 4. Academic and NGO literature

- Transport & Environment (2022 briefing and impact assessment) argues that:
  - the default slip values are too low;
  - GWP20 should be used;
  - LBSI slip was missing (2.6% was later added).
  - It also argues for an RFNBO multiplier of 5.
  - https://uploads.transportenvironment.org/production/files/20220324_TE-Report-FuelEU-Maritime.pdf
- ICCT (FUMES 2024) measured slip above the IMO and EU defaults on some engines.
- Comillas IIT working paper IIT-26-113WP notes that the FuelEU penalty is non-linear in the
  level of compliance (https://repositorio.comillas.edu/jspui/retrieve/841559/IIT-26-113WP).
  This is prior art for our penalty remark M7.
- GESAMP-LCA WG (IMO) recommended revised methane-slip defaults (2.6% for 4-stroke MS Otto,
  1.5% for 2-stroke Otto). They are **not adopted** as of MEPC 84 (April/May 2026).
  MEPC.1/Circ.926 (29 June 2026) adds only one ethanol pathway.
- I found no paper that:
  - recomputes the Cf column from stoichiometry;
  - points out the NH3 "N/A" fallback (which assigns methane to a carbon-free fuel);
  - shows that OPS substitution can lower a ship's compliance balance;
  - shows that f_wind and RWD reverse sign for net-negative fuel mixes;
  - formalises any of the above.

## 5. Specific numerical items

- No source found discusses:
  - Cf(methanol) = 1.375 = 44/32 against the stoichiometric 1.3735;
  - ethanol 1.913 = 88/46;
  - propane 3.000 = 132/44 against 2.994.
  - These values come from the IMO EEDI guidelines (MEPC.364(79) and earlier) and are carried
    into MRV (Delegated Reg. 2023/2776) and into the IMO LCA Guidelines (MEPC.391(81)).
- Cross-regulation differences in GWPs are common knowledge among practitioners (ESSF Table 1
  lists AR4 for FuelEU; IMO LCA uses AR5 28/265). I found no source that sets them side by side
  with the MRV/ETS value (Delegated Reg. 2020/1044, AR5: 28/265) as **one physical gram of
  slipped methane priced three ways**.

## Positioning

The new contributions are:

1. an exact, rational recomputation, mechanically checked in Lean, of the stoichiometric
   anomalies, including a convention-free inconsistency between the propane and butane rows;
2. the carbon-conservation violation created by the NH3 "N/A" fallback;
3. the OPS substitution theorem;
4. the sign reversal of the reward factors for negative intensities;
5. the 24-language numeric table diff (Dutch: NH3 WtT missing; Lithuanian: NH3 CH4 = 0);
6. the GJ/MJ inconsistency in COM(2026) 620.

The following are known or intended, and are stated as such:

- the RFNBO multiplier;
- the treatment of all slip as methane;
- surplus lost through energy saving in the wind case (ESSF);
- the penalty non-linearity (Comillas);
- the slip-default debate (T&E, ICCT, GESAMP).
