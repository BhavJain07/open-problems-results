"""Build sweep-coverage state JSON files from secondary compilations (NCSL, NASS).
All events here are verified=False (compilation words, not statute text).
Run: python3 -I build_sweep.py <out_dir>
"""
import json, sys, os

CAN = "https://www.ncsl.org/elections-and-campaigns/canvass-deadlines"
CERT = "https://www.ncsl.org/elections-and-campaigns/election-certification-deadlines"
T11 = "https://www.ncsl.org/elections-and-campaigns/table-11-receipt-and-postmark-deadlines-for-absentee-mail-ballots"
REC = "https://www.ncsl.org/elections-and-campaigns/election-recounts"
CON = "https://www.ncsl.org/elections-and-campaigns/contested-election-deadlines"
NASS = "https://www.nass.org/sites/default/files/reports/summary-canvass-certification-laws-oct2024.pdf"

def off(n, sem="no_later_than_after", unit="calendar", anchor="E"):
    return {"type": "offset", "anchor": anchor, "n": n, "unit": unit, "semantics": sem}
def ab(rule):
    return {"type": "absolute", "rule": rule}
def fed(rule):
    return {"type": "federal", "rule": rule}
def nodl(sem):
    return {"type": "none", "semantics": sem}

def ev(id, label, kind, after, deadline, cit, url, quote, notes="", cond="", pres=False):
    return {"id": id, "label": label, "kind": kind, "after": after, "deadline": deadline,
            "presidential_specific": pres, "conditional": cond, "citation": cit, "url": url,
            "quote": quote, "verified": False, "notes": notes}

def mail(n_or_dl, cit, quote, notes=""):
    dl = n_or_dl if isinstance(n_or_dl, dict) else off(n_or_dl)
    return ev("mail_receipt", "Last day for domestic mail ballots to be received", "voter", ["E"] if dl.get("n", 0) else [],
              dl, cit, T11, quote, notes)
def uoc(n_or_dl, cit, quote, notes=""):
    dl = n_or_dl if isinstance(n_or_dl, dict) else off(n_or_dl)
    return ev("uocava_receipt", "Last day for UOCAVA ballots to be received", "voter", ["E"] if dl.get("n", 0) else [],
              dl, cit, T11, quote, "From NCSL UOCAVA receipt table (second table on the Table 11 page). " + notes)

ON_E = off(0, sem="on_nth_day_after")

def state(code, name, events, terminal="governor_certificate", cbc="unclear", cbc_cit="", worst="",
          conflicts=None, changes=None, oq=None):
    return {"state": code, "name": name, "coverage": "sweep", "retrieved": "2026-12-12",
            "law_current_through": "unknown (secondary compilations: NCSL pages updated 2024-11-05 to 2026-10-19; NASS Oct 2024)",
            "time_computation": {"excludes_first_day": True, "includes_last_day": True,
                                 "weekend_holiday_rollover": "unclear", "applies_to_election_code": "unclear",
                                 "citation": "", "url": "", "quote": ""},
            "holidays": [], "events": events, "terminal": terminal,
            "contest_blocks_certificate": cbc, "contest_blocks_citation": cbc_cit,
            "worst_case_notes": worst, "conflicts": conflicts or [], "post_2022_changes": changes or [],
            "open_questions": (oq or []) + [
                "PARTIAL SWEEP: built from secondary compilations only; official statute spot-check not yet done for this state.",
                "Recount request window: not stated in NCSL/NASS compilations unless given in an event above; none found so far."]}

GOV_NONE = lambda cit="", q="", url=CERT, notes="": ev("governor_certificate", "Governor issues certificate of ascertainment", "admin",
    ["state_canvass"], nodl("no deadline stated in compilations"), cit, url, q,
    notes or "No statutory deadline for the governor's certificate found in NCSL/NASS compilations.")

S = {}

S["AL"] = state("AL", "Alabama", [
    mail(ON_E, "Ala. Code § 17-11-18", "Must be received by noon on Election Day."),
    uoc(7, "Ala. Code §17-11-18", "Must be received by seven days after election if returned by mail if postmarked by Election Day."),
    ev("county_canvass", "County canvassing board statement of returns", "admin", ["E", "uocava_receipt"], ab("second Friday after election day"),
       "Ala. Code § 17-12-15, 17-12-16", CAN, "Second Friday after election."),
    ev("county_return_electors", "County returns for presidential electors sent to Secretary of State", "admin", ["county_canvass"],
       off(5, anchor="county_canvass", sem="within_after"), "Ala. Code § 17-14-33", CERT,
       "In all elections for electors for president and vice president, the canvassing board of each county must, within five days after making the statement of the county vote by precincts, return the result of the same to the secretary of state",
       pres=True),
    ev("state_canvass", "State canvassing board certifies returns", "admin", ["county_return_electors"], off(22),
       "Ala. Code § 17-12-17", CAN, "22 days after the election.",
       "NCSL certification brief gives a presidential-specific rule instead: 'Presidential electors: within 15 days of the time for making returns (Ala. Code § 17-14-34).' See conflicts."),
    ev("recount_auto", "Automatic recount", "admin", ["state_canvass"], nodl("N/A (no completion deadline in compilation)"),
       "Ala. Code § 17-16-20", REC, "Less than 0.5% of the votes cast for the office or the ballot measure. | N/A",
       "NASS: 'The recount must commence within 72 hours of certification of election results by the county or state canvassing board (as applicable). (17-16-20).'",
       cond="margin < 0.5%"),
    GOV_NONE(),
], conflicts=[{"description": "Two compilation rules for the state canvass of presidential electors: 22 days after election (general state canvass) vs. 'within 15 days of the time for making returns' (presidential electors). If returns are due county canvass (E+10) + 5 days = E+15, the latter could reach about E+30.",
               "citations": ["Ala. Code § 17-12-17", "Ala. Code § 17-14-33", "Ala. Code § 17-14-34"],
               "quotes": ["22 days after the election.", "Presidential electors: within 15 days of the time for making returns (Ala. Code § 17-14-34)."]}],
  oq=["Contest of presidential-elector election: NCSL lists only state legislative and constitutional offices; none found for electors.",
      "Spot-check Ala. Code §§ 17-14-33, 17-14-34 and 17-12-17 (presidential chain may exceed E+28)."])

S["AK"] = state("AK", "Alaska", [
    mail(10, "Alaska Stat. §15.20.081(e) and (h)", "Must be received within 10 days if postmarked on or before Election Day."),
    uoc(15, "Alaska Stat. §15.20.081(h)", "Must be received by close of business on the 15th day following a general election if mailed by Election Day."),
    ev("county_canvass", "Election boards certify precinct returns", "admin", ["E"], off(1), "Alaska Stat. § 15.15.370", CAN, "Day after election."),
    ev("state_canvass", "State ballot counting review and certification by Director of Elections", "admin", ["uocava_receipt"],
       nodl("begins no later than 16th day after the election and continues 'until completion'"), "Alaska Stat. § 15.15.440, 15.15.450", CAN,
       "Begins no later than 16th day after the election and continues “until completion”. (Alaska Stat. § 15.15.440)"),
    ev("recount_auto", "Automatic recount (tie vote)", "admin", ["state_canvass"], off(10, anchor="recount_auto_start", sem="within_after"),
       "Alaska Stat. § 15.15.460, §15.15.480", REC, "Tie vote. | Within 10 days after the recount begins.", cond="tie vote"),
    ev("contest_file", "Last day to file election contest", "party", ["state_canvass"], off(10, anchor="state_canvass", sem="within_after"),
       "Alaska Stat. § 15.20.550", CON, "Action may be brought in the superior court within 10 days after the completion of the state review. (Alaska Stat. § 15.20.550) | Not specified."),
    GOV_NONE(),
], oq=["State certification has no completion deadline in compilations (open-ended review). Spot-check §§ 15.15.440-.450.",
       "recount_auto anchor 'recount_auto_start' is not a defined event; recount start date not found.",
       "Requested recount: 'A defeated candidate or 10 qualified voters' (§ 15.20.430); window not found.",
       "No deadline for deciding the contest found."])

S["AR"] = state("AR", "Arkansas", [
    mail(ON_E, "Ark. Stat. Ann. § 7-5-411", "Must be received by 7:30 p.m. on Election Day."),
    uoc(10, "Ark. Code. Ann. §7-5-411(a)(1)(A)(ii)", "Must be received by 5 p.m., 10 days after the election if postmarked by Election Day."),
    ev("county_canvass", "County clerks transmit presidential-elector abstract to governor and SOS", "admin", ["uocava_receipt"], off(8),
       "Ark. Stat. Ann. § 7-8-304", CAN, "Presidential electors: 8 days after election. (Ark. Stat. Ann. § 7-8-304)", pres=True,
       notes="UOCAVA ballots may be received until E+10, after this E+8 county deadline (apparent tension)."),
    ev("state_canvass", "Winner of presidential electors declared", "admin", ["county_canvass"], off(20, sem="within_after"),
       "Ark. Stat. Ann. § 7-8-304", CAN, "Presidential electors: winner declared within 20 days of election. (Ark. Stat. Ann. § 7-8-304)", pres=True),
    ev("governor_certificate", "Governor certifies electors", "admin", ["state_canvass"], off(5, anchor="state_canvass", sem="within_after"),
       "Ark. Stat. Ann. § 7-8-305", CAN, "certified 5 days later. (Ark. Stat. Ann. § 7-8-305)", pres=True,
       notes="NCSL cert brief: 'the governor must certify results within five days of canvass (Ark. Stat. Ann. § 7-8-305).'"),
], worst="Compilation chain: county E+8 -> state declaration E+20 -> governor certificate E+25.",
  conflicts=[{"description": "UOCAVA receipt deadline (E+10) falls after the presidential county abstract deadline (E+8).",
              "citations": ["Ark. Code § 7-5-411", "Ark. Code § 7-8-304"], "quotes": ["Must be received by 5 p.m., 10 days after the election if postmarked by Election Day.", "Presidential electors: 8 days after election."]}],
  oq=["Contest of presidential electors: NCSL lists county offices (20 days, § 7-5-801), legislative/executive (legislature) and 'All other offices: No deadlines are specified (§ 7-5-806)'; none found for electors.",
      "Requested recount: 'Any candidate dissatisfied with the returns' (§ 7-5-319); window not found. No automatic recount listed."])

S["CO"] = state("CO", "Colorado", [
    mail(ON_E, "Colo. Rev. Stat. § 1-7.5-107(4)(b)(II)", "Must be received by 7 p.m. on Election Day."),
    uoc(8, "Colo. Rev. Stat. §1-8.3-111, 1-8.3113", "Must be received by close of business on the eighth day after Election Day if sent by Election Day."),
    ev("county_canvass", "County clerk transmits statewide abstract to SOS", "admin", ["uocava_receipt"], off(22), "Colo. Rev. Stat. § 1-10-102", CAN,
       "Not later than the 22nd day after the election. (Colo. Rev. Stat. § 1-10-102)"),
    ev("state_canvass", "SOS compiles returns, determines and orders recounts", "admin", ["county_canvass"], off(27), "Colo. Rev Stat § 1-10-103", CAN,
       "Not later than the 27th day after the election. (Colo. Rev Stat § 1-10-103)"),
    ev("recount_auto", "Automatic recount complete", "admin", ["state_canvass"], off(31), "Colo. Rev. Stat. § 1-10.5-101, § 1-10.5-102(2), §1-10.5-103", REC,
       "Less than or equal to 0.5% of the highest vote cast in that election contest. | By the 31st day after the election.", cond="margin <= 0.5% of highest vote"),
    ev("contest_file", "Last day to file presidential-elector contest in Supreme Court", "party", ["E"], off(24), "Colo. Rev. Stat. § 1-11-204", CON,
       "Contests must be filed with the state supreme court no later than 24 days after an election. (Colo. Rev. Stat. § 1-11-204)", pres=True),
    ev("contest_decision", "Supreme Court rules on presidential-elector contest", "court", ["contest_file"], fed("6 days before electors meet"),
       "Colo. Rev. Stat. § 1-11-204", CON, "The supreme court is required to rule on a contest before the deadline to issue and submit the certificate of ascertainment. (Colo. Rev. Stat. § 1-11-204)",
       pres=True, notes="Encoded as the federal certificate deadline (E+36); exact statutory wording to be checked."),
    ev("governor_certificate", "Governor signs elector certificates", "admin", ["state_canvass", "recount_auto", "contest_decision"], fed("electors meeting"),
       "Colo. Rev. Stat. § 1-11-107", CERT, "the governor signs and affixes the seal of the state to the certificates and delivers one certificate to each elector on or before the day of the electors' meeting on the first Tuesday after the second Wednesday in December (Colo. Rev. Stat. § 1-11-107)",
       notes="This is the elector certificate of election; the § 5 certificate of ascertainment deadline under § 1-11-204 is the federal E+36."),
], worst="Compilation chain: county E+22 -> state E+27 -> automatic recount E+31; contest filed by E+24 and decided before certificate deadline.",
  oq=["Spot-check § 1-10.5-102 (recount by E+31, later than E+28) and § 1-11-204 wording.",
      "Requested recount (§ 1-10.5-106): losing candidate/party; window not found."])

S["CT"] = state("CT", "Connecticut", [
    mail(ON_E, "Conn. Gen. Stat. § 9-140b", "Must be received by the close of polls on Election Day."),
    uoc(ON_E, "Conn. Gen. Stat. § 9-158g", "Must be received by the close of polls on Election Day."),
    ev("county_canvass", "Municipal returns to Secretary of the State", "admin", ["E"], off(2), "Conn. Gen. Stat. § 9-314", CAN, "48 hours after the polls close. (Conn. Gen. Stat. § 9-314)"),
    ev("state_canvass", "Treasurer, Secretary, Comptroller canvass presidential-elector votes and declare", "admin", ["county_canvass"],
       ab("last Wednesday of November"), "Conn. Gen. Stat. § 9-315", CAN,
       "Presidential electors and members of Congress: last Wednesday of the month they were cast. (Conn. Gen. Stat. § 9-315)", pres=True),
    ev("recount_auto", "Automatic recount", "admin", ["county_canvass"], nodl("N/A"), "Conn. Gen. Stat. § 9-311a, § 9-311b", REC,
       "Less than 0.5% of the total votes cast for the office but not more than 2,000 votes, or less than 20 votes. A recount is automatic in the event of a tied vote as well. | N/A",
       cond="margin < 0.5% (<= 2,000 votes) or < 20 votes or tie"),
    ev("contest_file", "Last day to file presidential-elector contest", "party", ["E"], off(14, sem="within_after"), "Conn. Gen. Stat. § 9-323", CON,
       "Complaints must be filed within 14 days after the election, or if it relates to the manual tabulation of paper ballots, within seven days after that is completed.", pres=True),
    ev("contest_decision", "Court certifies contest finding to Secretary of the State", "court", ["contest_file"],
       ab("day before first Tuesday after second Wednesday in December"), "Conn. Gen. Stat. § 9-323", CON,
       "The court must certify results of their finding to the secretary of state before the first Tuesday after the second Wednesday in December. Court may order a new election as part of their finding. (Conn. Gen. Stat. § 9-323)",
       pres=True, notes="The first Tuesday after the second Wednesday in December is the federal electors' meeting day (E+42); 'before' it allows the decision through E+41, i.e. after the E+36 certificate deadline."),
    GOV_NONE(),
], worst="Compilation: state canvass last Wednesday of November (E+22 in 2028); a § 9-323 contest may run until the day before electors meet (E+41).",
  oq=["Spot-check §§ 9-315 and 9-323 (absolute-date rules; contest decision can extend past E+36). Raw text saved: sources/sweep/ct_chap146.txt (not yet read).",
      "Governor certificate deadline: none found."])

S["DE"] = state("DE", "Delaware", [
    mail(ON_E, "Del. Code Ann. tit. 15, § 5508", "Must be received by the close of polls on Election Day."),
    uoc(ON_E, "Del. Code Ann. tit. 15, § 5508", "Must be received by the close of polls on Election Day."),
    ev("county_canvass", "Superior Court canvass in each county", "court", ["E"], off(2, sem="on_nth_day_after"), "Del. Const. Art. V §6; Del. Code Ann. tit. 15, § 5701", CAN,
       "10 a.m. on the second day after the election. (Del. Const. Art. V §6 and Del. Code Ann. tit. 15, § 5701). Deadline for completion is not specified.",
       notes="Date the canvass begins; completion deadline not specified."),
    ev("state_canvass", "Governor examines returns and declares electors elected", "admin", ["county_canvass"], nodl("without delay"),
       "Del. Code Ann. tit. 15, § 5710-5713", CERT, "The governor shall, without delay after receiving the results from each county, examine the returns and declare the persons elected (Del. Code Ann. tit. 15, § 5710, § 5711, § 5712, § 5713).", pres=True),
    ev("contest_file", "Notice of intent to contest presidential electors", "party", ["state_canvass"], off(10, anchor="state_canvass", sem="within_after"),
       "Del. Code Ann. tit. 15, § 5921", CON, "Intent to contest must be filed within 10 days of the proclamation of the governor. (Del. Code Ann. tit. 15, § 5921) | Not specified.", pres=True),
    GOV_NONE(),
], oq=["State certification: NCSL canvass table says 'Not specified.' Spot-check tit. 15 §§ 5701-5713.",
       "Automatic recount: NCSL says § 5702(e) applies only to state legislators and county offices; statewide candidate may apply to court if margin < 1,000 votes or 0.5% (§ 5702(c)); window not found.",
       "Contest decision deadline: none found ('Not specified')."])

S["DC"] = state("DC", "District of Columbia", [
    mail(10, "D.C. Code Ann § 1-1001.05(a)(10B)", "Must be received within ten days of the election if postmarked on or before Election Day."),
    uoc(10, "D.C. Code Ann. §1-1001.05(10B)", "Must be received no later than the 10th day after the election if postmarked by Election Day."),
    ev("state_canvass", "Board of Elections certifies results", "admin", ["uocava_receipt"], nodl("no timing stated in compilation"),
       "3 DCMR § 806; 813", NASS, "Following the tabulation of ballots, a consolidated report of results is produced. The Board of Elections certifies the results of each election. (3 DCMR § 806; 813)"),
    ev("recount_auto", "Automatic recount", "admin", ["state_canvass"], nodl("N/A"), "D.C. Code § 1-1001.11", REC, "Less than 1% of the total votes cast for the office. | N/A", cond="margin < 1%"),
    ev("recount_request", "Candidate recount petition", "party", ["state_canvass"], off(7, anchor="state_canvass", sem="within_after"),
       "D.C. Code § 1-1001.11, CDCR 3-810", REC, "Within seven days after the Board certifies the results of an election, a candidate may petition the Board in writing and specify the precincts in which the recount shall be conducted."),
    GOV_NONE(),
], oq=["DC has no row in the NCSL canvass, certification or contest tables; certification deadline none found. Spot-check D.C. Code § 1-1001.05/.11 and DCMR.",
       "Who issues DC's certificate of ascertainment (Mayor) and deadline: none found.",
       "Contest (petition to D.C. Court of Appeals per NCSL recount table): deadline none found."])

S["HI"] = state("HI", "Hawaii", [
    mail(ON_E, "Hawaii Rev. Stat. § 11-104", "Must be received by the close of polls on Election Day."),
    uoc(ON_E, "Haw. Rev. Stat. §15D-10", "Must be received by close of polls on Election Day."),
    ev("county_canvass", "County tabulations", "admin", ["E"], off(5, sem="within_after"), "Hawaii Rev. Stat. § 11-108(e)", CAN, "Within five days following the election. (Hawaii Rev. Stat. § 11-108(e))"),
    ev("recount_auto", "Automatic recount", "admin", ["county_canvass"], off(5, unit="business"), "Haw. Rev. Stat. § 11-158", REC,
       "100 votes or fewer or 0.5% of the total votes cast for the contest, whichever is greater. | By the fifth business day after the election.", cond="margin <= greater of 100 votes or 0.5%"),
    ev("contest_file", "Last day to file election contest", "party", ["E"], off(20), "Hawaii Rev. Stat. § 11-174.5", CON,
       "Complaint must be filed no later than 4:30 p.m. on the 20th day following the election. (Hawaii Rev. Stat. § 11-174.5) | Not specified."),
    ev("state_canvass", "Chief Election Officer certifies presidential electors", "admin", ["county_canvass"], ab("11-30"),
       "Hawaii Rev. Stat. § 14-24", CERT, "Presidential electors: Not later than 4:30 p.m. on the last day of the month of the election, or as soon as the returns have been received from all counties in the state, if received before that time (Hawaii Rev. Stat. § 14-24).", pres=True),
    GOV_NONE(),
], conflicts=[{"description": "Automatic recount trigger: NCSL recount table says 100 votes or 0.5% (whichever greater); NASS (Oct 2024) says 100 votes or .25%; NCSL 2025 enactments reportedly says trigger moved to 0.5% from 0.25% (not read directly).",
               "citations": ["Haw. Rev. Stat. § 11-158"], "quotes": ["100 votes or fewer or 0.5% of the total votes cast for the contest, whichever is greater.", "equal to or less than 100 votes or .25% of the total votes cast for that contest, whichever is greater."]}],
  oq=["Spot-check HRS § 14-24 (absolute date) and § 11-158.", "Contest decision deadline: none found."])

S["ID"] = state("ID", "Idaho", [
    mail(ON_E, "Idaho Code § 34-1005", "Must be received by 8 p.m. on Election Day."),
    uoc(ON_E, "Idaho Code §34-1005", "Must be received by 8 p.m. on Election Day."),
    ev("county_canvass", "County board of canvassers", "admin", ["E"], off(9), "Idaho Code § 34-1205", CAN, "Nine days after the election. (Idaho Code § 34-1205)"),
    ev("state_canvass", "State board of canvassers", "admin", ["county_canvass"], off(21, sem="within_after"), "Idaho Code § 34-1211", CAN, "21 days after the election. (Idaho Code § 34-1211)"),
    ev("contest_file", "Last day to file election contest", "party", ["state_canvass"], off(20, anchor="state_canvass", sem="within_after"), "Idaho Code § 34-2008, 34-2108", CON,
       "Must be filed within 20 days after the votes are canvassed. (Idaho Code § 34-2008, 34-2108) | Not specified."),
    ev("governor_certificate", "Elector certificates delivered", "admin", ["state_canvass"], ab("second Wednesday in December"), "Idaho Code § 34-1501", CERT,
       "Presidential electors: Certificates must be delivered on or before the second Wednesday in December (Idaho Code § 34-1501).", pres=True),
], conflicts=[{"description": "State canvass: NCSL says within 21 days; NASS (Oct 2024) says 'within 15 days after the election'. NASS also says county canvass 10 days (pre-H 873).",
               "citations": ["Idaho Code § 34-1211"], "quotes": ["21 days after the election.", "meet within 15 days after the election to canvass and certify election results"]}],
  changes=[{"act": "H 873", "year": 2026, "summary": "County canvass deadline moved from 10 to 9 days after the election (per Ballotpedia News, 2026-09-09).", "citation": "Idaho Code § 34-1205"}],
  oq=["Spot-check § 34-1211 (sources disagree 15 vs 21 days).", "Contest filed up to 20 days after state canvass (E+41); no decision deadline found.",
      "Requested recount: any candidate (§ 34-2301); window not found."])

S["IN"] = state("IN", "Indiana", [
    mail(ON_E, "Ind. Code § 3-11.5-4-7", "Must be received by 6 p.m. on Election Day."),
    uoc(10, "Ind. Code § 3-12-1-17", "Must be received by noon, 10 days after the election if postmarked by Election Day."),
    ev("county_canvass", "Circuit court clerk certified statement to Election Division", "admin", ["uocava_receipt"], ab("second Monday after election day (noon)"),
       "Ind. Code § 3-12-5-5 and 3-12-5-6", CAN, "Noon on the second Monday following the election. (Ind. Code § 3-12-5-5 and 3-12-5-6)"),
    ev("state_canvass", "Election Division canvass for presidential electors", "admin", ["county_canvass"], ab("last Tuesday in November (noon)"),
       "Ind. Code § 3-12-5-7", CAN, "Noon on the last Tuesday in November. (Ind. Code § 3-12-5-7)"),
    ev("recount_request", "Last day to file recount/contest petition (presidential)", "party", ["E"], off(17),
       "Ind. Code § 3-12-11-2", CON, "A candidate must file no later than noon, 14 days after Election Day. The chair of a state or county political party must file no later than noon, 17 days after Election Day. (Ind. Code § 3-12-11-2)", pres=True),
    ev("recount_complete", "Presidential recount or contest concluded", "court", ["recount_request"], fed("6 days before electors meet"),
       "Ind. Code § 3-12-11-19.5", CON, "As required under 3 U.S.C. 5, any recount or contest proceeding concerning the election of presidential electors must be concluded not later than six. (6) days before the time fixed by federal law for the meeting of the presidential electors. (Ind. Code § 3-12-11-19.5)", pres=True),
    ev("governor_certificate", "Governor prepares commissions", "admin", ["state_canvass", "recount_complete"], ab("first Tuesday in December (noon)"),
       "Ind. Code § 3-12-5-8", CERT, "Presidential electors and other state offices: Governor prepares candidate commissions by noon on first Tuesday in December and transmits to Elections Division; Elections Division delivers to candidates no later than second Tuesday in December (Ind. Code § 3-12-5-8)."),
], worst="Compilation: state canvass last Tuesday of November (E+21 in 2028); recount/contest must end E+36.",
  oq=["Spot-check §§ 3-12-5-7, 3-12-5-8, 3-12-11-19.5 (absolute dates; presidential-specific federal clause)."])

S["IA"] = state("IA", "Iowa", [
    mail(ON_E, "Iowa Code § 53.17(2)", "Must be received before the close of polls on Election Day."),
    uoc(ab("noon on the Monday following election day"), "Iowa Code §53.44", "Must be received by noon on the Monday following the election if postmarked by the day before Election Day."),
    ev("county_canvass", "County abstracts to state commissioner", "admin", ["uocava_receipt"], off(13, sem="within_after"), "Iowa Code § 50.30", CAN, "Within 13 days after the election. (Iowa Code § 50.30)"),
    ev("state_canvass", "State board of canvassers", "admin", ["county_canvass"], off(27), "Iowa Code § 50.38", CAN,
       "Not later than 27 days after the election. (Iowa Code § 50.38) State canvass shall be delayed with respect to any office to which a recount pertains. (Iowa Code § 50.48(6))"),
    ev("contest_file", "Presidential-elector contest filed", "party", ["state_canvass"], off(2, anchor="state_canvass", sem="within_after"), "Iowa Code § 60.4", CON,
       "Must be filed within two days from the day on which the returns are canvassed by the state board of canvassers. (Iowa Code § 60.4)", pres=True),
    ev("contest_decision", "Final judgment on presidential-elector contest", "court", ["contest_file"], ab("6 days before first Monday after second Wednesday in December"),
       "Iowa Code § 60.5", CON, "Trials for contests of presidential and congressional elections must be conducted such that a final determination and judgment shall be rendered at least six days before the first Monday after the second Wednesday in December. (Iowa Code § 60.5)",
       pres=True, notes="Refers to the pre-ECRA electors' meeting day (first Monday after second Wednesday); resulting date is E+35, one day before the federal E+36."),
    GOV_NONE(),
], oq=["Spot-check Iowa Code § 60.5 (outdated federal-date reference) and § 50.48 (recount delays canvass).",
       "Requested recount window (§ 50.48): not in fetched compilations; a 2025 change (request by 5 p.m. day after canvass) was reported in an NCSL 2025 enactments summary seen only via search result, not read."])

S["KS"] = state("KS", "Kansas", [
    mail(3, "Kan. Stat. Ann. § 25-1132", "Must be received by the third day after an election if postmarked by Election Day. Note: the current statute is temporarily enjoined, thus the requirement for ballots to be received by 7 p.m. on Election Day is not currently in effect.",
         "SB 4 (2025) set Election Day receipt; enjoined (NCSL, July 2026). Status for 2028 uncertain."),
    uoc(ON_E, "Kan. Stat. Ann. §25-1221, 25-1222", "Must be received by the close of polls on Election Day."),
    ev("county_canvass", "County canvass / abstract due to SOS", "admin", ["mail_receipt"], ab("second Tuesday after election day"), "Kan. Stat. Ann. § 25-3203", CAN, "Second Tuesday after the election. (Kan. Stat. Ann. § 25-3203)"),
    ev("state_canvass", "State Board of Canvassers", "admin", ["county_canvass"], ab("12-01"), "Kan. Stat. Ann. § 25-3206(b)", CAN,
       "Must begin no later than Dec. 1. (Kan. Stat. Ann. § 25-3206(b))", notes="Deadline to BEGIN; cert brief: 'They may recess from time to time until the canvass is completed.' No completion deadline."),
    ev("contest_file", "Notice of contest", "party", ["state_canvass"], off(5, anchor="state_canvass", sem="within_after"), "Kan. Stat. Ann § 25-1439", CON,
       "The notice of contest shall be filed within five days after the certificate of election is issued. (Kan. Stat. Ann § 25-1439)"),
    GOV_NONE(),
], conflicts=[{"description": "NCSL UOCAVA table lists Election Day receipt for UOCAVA ballots while the domestic table lists postmark + 3 days under the injunction.",
               "citations": ["Kan. Stat. Ann. § 25-1132", "§ 25-1221"], "quotes": []}],
  changes=[{"act": "SB 4", "year": 2025, "summary": "Mail ballot receipt by 7 p.m. Election Day; preliminarily enjoined July 2026 (NCSL).", "citation": "Kan. Stat. Ann. § 25-1132"}],
  oq=["Spot-check § 25-3206 (Dec. 1 absolute start date, no completion deadline).", "Contest decision deadline: none found.", "Requested recount: any candidate (§ 25-3107); window not found."])

S["KY"] = state("KY", "Kentucky", [
    mail(ON_E, "Ky. Rev. Stat. §117.086", "Must be received before the close of polls on Election Day."),
    uoc(ON_E, "Ky. Rev. Stat. §117A.090", "Must be received by the close of polls on Election Day."),
    ev("county_canvass", "County results to State Board", "admin", ["E"], ab("Friday after election day (noon)"), "Ky. Rev. Stat. § 118.425(4)", CERT,
       "Counties must certify results to the State Board of Elections no later than noon on Friday following the election. (Ky. Rev. Stat. § 118.425(4) May be delayed in the event of a recount or recanvass (Ky. Rev. Stat. § 117.305)."),
    ev("state_canvass", "State Board of Elections canvass", "admin", ["county_canvass"], ab("third Monday after election day"), "Ky. Rev. Stat. § 118.425(5)", CAN,
       "No later than the third Monday after the election. (Ky. Rev. Stat. § 118.425(5))"),
    ev("recount_auto", "Automatic recount", "admin", ["state_canvass"], nodl("within 14 days, Sundays excluded (anchor unclear)"), "Ky. Rev. Stat. § 120.157", REC,
       "0.5% or less of the votes cast for the office. | Within 14 days, Sundays excluded.", cond="margin <= 0.5%"),
    GOV_NONE(),
], conflicts=[{"description": "County deadline: NCSL canvass table says 'Noon on the Tuesday following the election'; NCSL certification brief and NASS say noon Friday following.",
               "citations": ["Ky. Rev. Stat. § 118.425(4)"], "quotes": ["Noon on the Tuesday following the election.", "no later than noon on Friday following the election"]}],
  oq=["Spot-check KRS 118.425 and 120.157.", "Presidential-elector contest: NCSL lists governor, legislators and 'All Other' (30 days, KRS 120.155; recount request within 10 days, KRS 120.185); electors none found."])

S["LA"] = state("LA", "Louisiana", [
    mail(off(1, sem="before_anchor"), "La. Rev. Stat. Ann. § 18:1308, 18:1311", "All absentee ballots, regardless of return method, must be received by 4:30 p.m. on the day before the election."),
    uoc(ON_E, "La. Rev. Stat. Ann. §18:1311(D)", "Must be received by the close of polls on Election Day."),
    ev("county_canvass", "Parish returns to SOS", "admin", ["E"], off(6), "La. Rev. Stat. Ann. § 18:574(3)", CAN, "Noon on the sixth day after the election. (La. Rev. Stat. Ann. § 18:574(3))"),
    ev("state_canvass", "SOS state canvass", "admin", ["county_canvass"], off(14), "La. Rev. Stat. Ann. § 18:574", CAN,
       "On or before the 14th day after the election, if no contest has been filed. (La. Rev. Stat. Ann. § 18:574)",
       notes="NCSL cert brief: 'Within 30 days after the date on which a general election is scheduled to be held, the secretary of state shall certify the name of each candidate elected' (§ 18:513)."),
    ev("contest_file", "Last day to file election contest", "party", ["E"], off(9), "La. Rev. Stat. § 18:1405", CON,
       "Must be filed no later than 4:30 p.m. on the ninth day after the election (La. Rev. Stat. § 18:1405)"),
    GOV_NONE(),
], oq=["Spot-check § 18:574 vs § 18:513 (14 vs 30 days).", "Contest decision deadline: none found.", "Requested recount (§ 18:1313): window not found."])

S["ME"] = state("ME", "Maine", [
    mail(ON_E, "Me. Rev. Stat. Ann. tit. 21-A, § 755", "Must be received by the close of polls on Election Day."),
    uoc(ON_E, "Me. Rev. Stat. Ann. tit. 21-A, §782, 755", "Must be received before the close of polls on Election Day."),
    ev("county_canvass", "Municipal clerk return to SOS", "admin", ["E"], off(2, unit="business"), "Me. Rev. Stat. Ann. tit. 21A, § 711", CAN, "5 p.m. second business day after election. (Me. Rev. Stat. Ann. tit. 21A, § 711)"),
    ev("state_canvass", "SOS tabulation to governor", "admin", ["county_canvass"], off(20, sem="within_after"), "Me. Rev. Stat. Ann. tit. 21A, § 722", CAN, "Within 20 days after the election. (Me. Rev. Stat. Ann. tit. 21A, § 722)"),
    ev("recount_auto", "Automatic recount (tie)", "admin", ["state_canvass"], nodl("N/A"), "", REC, "Tie vote. | N/A", cond="tie vote"),
    ev("governor_certificate", "Governor issues certificates", "admin", ["state_canvass"], nodl("within a reasonable time"), "Me. Rev. Stat. tit. 21-A § 724", NASS,
       "The Governor issues certificates of election within a reasonable time after an election."),
], oq=["Contest: NCSL 'Not specified.' for both; none found.", "Requested recount (§ 737-A): window not found."])

S["MD"] = state("MD", "Maryland", [
    mail(ab("second Friday after election day (10 a.m.)"), "Md. Code, Election Law, § 9-309, 11-302", "Must be received within 10 days after the election by 10 a.m. if postmarked on or before Election Day.",
         "NCSL recent enactments: SB 949 (2026) sets 10 a.m. on the second Friday after the election; bifurcated if federal law requires Election Day receipt."),
    uoc(ab("second Friday after election day (10 a.m.)"), "Md. Election Law Code Ann. §", "Must be received by 10 a.m. on the second Friday after the election if postmarked on or before Election Day."),
    ev("county_canvass", "Local board certified results to State", "admin", ["uocava_receipt"], ab("second Friday after election day, or within 48 hours after canvass completion if later"),
       "Md. Election Code Ann. § 11-401", CAN, "Second Friday after election, or within 48 hours if canvass is completed after this date. (Md. Election Code Ann. § 11-401)"),
    ev("state_canvass", "Board of State Canvassers", "admin", ["county_canvass"], off(30, sem="within_after"), "Md. Election Code Ann. § 11-503", CAN,
       "Within 30 days after the election (Md. Election Code Ann. § 11-503)"),
    ev("contest_file", "Judicial challenge", "party", ["state_canvass"], off(7, anchor="state_canvass", sem="within_after"), "Md. Elec Code Ann §12-202", CON,
       "Within the earlier of 10 days after the act or omission became known to the petitioner or seven days after the election results are certified. (Md. Elec Code Ann §12-202)"),
    GOV_NONE(),
], conflicts=[{"description": "State canvass: NCSL canvass table says within 30 days; NCSL certification brief says the board 'convenes within 35 days of an election, may adjourn for not more than one day'. NASS says within 30 days.",
               "citations": ["Md. Election Law § 11-503"], "quotes": ["Within 30 days after the election", "The Board of State Canvassers convenes within 35 days of an election, may adjourn for not more than one day"]}],
  changes=[{"act": "SB 949", "year": 2026, "summary": "Mail ballot receipt 10 a.m. second Friday after election (per NCSL).", "citation": "Md. Election Law § 11-302"}],
  oq=["Spot-check § 11-503 (30 vs 35 days; > E+28).", "Requested recount (§ 12-101): window not in fetched compilations.", "Contest decision deadline: none found."])

S["MA"] = state("MA", "Massachusetts", [
    mail(3, "Mass. Gen. Laws Ann. ch. 54 § 93", "Must be received by 5 p.m. on the third day after the election if postmarked on or before Election Day."),
    uoc(10, "Mass. Gen. Laws Ann. ch. 54, §§95, 91C, 99", "Ballots mailed from outside the U.S: Must be received by 5 p.m. on the 10th day after the election if postmarked by Election Day."),
    ev("county_canvass", "Town/city clerks transmit to Secretary", "admin", ["uocava_receipt"], off(15, sem="within_after"), "Mass. Gen. Laws Ann. ch. 54, §112", CAN, "Within 15 days after the election. (Mass. Gen. Laws Ann. ch. 54, §112)"),
    ev("state_canvass", "Governor and council declare presidential electors by proclamation", "admin", ["county_canvass"], off(10, anchor="county_canvass", sem="within_after"),
       "Mass. Gen. Laws Ann. ch. 54, §118", CAN, "Presidential electors: winner declared 10 days after results received; certified 14 days after that if no contest is filed. (Mass. Gen. Laws Ann. ch. 54, §118)", pres=True),
    ev("governor_certificate", "Governor issues elector certificates", "admin", ["state_canvass"], off(14, anchor="state_canvass", sem="on_nth_day_after"),
       "Mass. Gen. Laws Ann. ch. 54, §118", CERT, "If no contest has been filed, the governor issues certificates of election 14 days after the proclamation (Mass. Gen. Laws Ann. ch. 54, § 118).", pres=True),
], worst="Compilation chain: clerks E+15 -> proclamation within 10 days (E+25) -> certificates 14 days after proclamation (E+39) -- later than E+36.",
  oq=["PRIORITY spot-check ch. 54 § 118 (chain reaches E+39; possible federal-deadline mismatch).",
      "Recount: petition of 1,000 voters statewide (ch. 54 § 135); window not found.", "Contest: NCSL 'Within 30 days of the election. (ch. 54, § 134)'; decision deadline none found."])

S["MS"] = state("MS", "Mississippi", [
    mail(off(5, unit="business"), "Miss. Code Ann. § 23-15-637", "Must be received within five business days of the election if postmarked on or before Election Day.",
         "HB 908 (2026) contingent Election-Day-eve rule applied only if SCOTUS held preemption; Watson v. RNC (June 29, 2026) held no preemption (NCSL)."),
    uoc(off(5, unit="business"), "Miss. Code Ann. §23-15-637, 23-15-699", "Must be received no more than five business days after the election if postmarked by Election Day."),
    ev("county_canvass", "County commissioners transmit statement", "admin", ["uocava_receipt"], off(10), "Miss. Code Ann. § 23-15-603", CAN, "Ten days after the election. (Miss. Code Ann. § 23-15-603)"),
    ev("state_canvass", "SOS sums votes and declares", "admin", ["county_canvass"], off(30), "Miss. Code Ann. § 23-15-605", CAN, "Thirty days after the election. (Miss. Code Ann. § 23-15-605)"),
    ev("contest_file", "Contest filed", "party", ["E"], off(20, sem="within_after"), "Miss. Code Ann. § 23-15-951", CON, "Within 20 days after the election. (Miss. Code Ann. § 23-15-951) | Not specified."),
    GOV_NONE(),
], oq=["Spot-check § 23-15-605 (E+30 > E+28). No recount process (court remedy only).", "Contest decision deadline: none found."])

S["MO"] = state("MO", "Missouri", [
    mail(ON_E, "Mo. Rev. Stat. § 115.293", "Must be received by the close of polls on Election Day."),
    uoc(ab("Friday after election day"), "Mo. Rev. Stat. §115.920", "Must be received by the Friday after Election Day."),
    ev("county_canvass", "County clerks certify elector returns to Governor", "admin", ["E"], off(8), "Mo. Rev. Stat. § 128.060", CAN, "Presidential electors: 8 days after the election. (Mo. Rev. Stat. § 128.060)", pres=True),
    ev("state_canvass", "Governor adds county returns and declares electors", "admin", ["county_canvass"], off(15, sem="on_nth_day_after"), "Mo. Rev. Stat. § 128.070", CAN,
       "Presidential electors: 15th day after the election. Mo. Rev. Stat. § 128.070", pres=True),
    ev("contest_decision", "Presidential-elector contest decided by joint vote of General Assembly", "admin", ["state_canvass"], nodl("not specified"),
       "Mo. Rev. Stat § 128.100", CON, "All contested elections for presidential electors shall be determined by a joint vote of both houses of the General Assembly. (Mo. Rev. Stat § 128.100) | Not specified.",
       pres=True, notes="NCSL table mislabels these Missouri rows as 'Tennessee'."),
    GOV_NONE(),
], oq=["Spot-check § 128.100 (legislative contest, no deadline) and § 128.070.", "Requested recount (§ 115.601; margin < 1%): window not found."])

S["MT"] = state("MT", "Montana", [
    mail(ON_E, "Mont. Code Ann. § 13-13-232", "Must be received by the close of polls on Election Day."),
    uoc(ON_E, "Mont. Code Ann. §13-21-226", "Must be received by 8 p.m. on Election Day."),
    ev("county_canvass", "County canvass", "admin", ["E"], off(14, sem="within_after"), "Mont. Code Ann. § 13-15-401", CAN,
       "Within 14 days of the election; ... If all returns are not received, the board shall postpone the canvass from day to day until all canvass returns are received."),
    ev("state_canvass", "Board of state canvassers", "admin", ["county_canvass"], off(27, sem="within_after"), "Mont. Code Ann. § 13-15-502", CAN, "Within 27 days after the election. (Mont. Code Ann. § 13-15-502)"),
    ev("recount_request", "Recount request", "party", ["state_canvass"], off(5, anchor="state_canvass", sem="within_after"), "Mont. Code Ann. § 13-16-201, 13-16-205", NASS,
       "The request must be filed with the Secretary of State within 5 days after the county or state canvass, depending on the office. (13-16-201)", cond="margin <= 0.25% (state-funded) or <= 0.5% (paid)"),
    ev("contest_file", "Contest filed", "party", ["state_canvass"], off(5, anchor="state_canvass"), "Mont. Code Ann. § 13-36-102", CON, "Five days after certification. (Mont. Code Ann. § 13-36-102)"),
    GOV_NONE(),
], oq=["Recount completion deadline: none found.", "Contest decision deadline: none found."])

S["NE"] = state("NE", "Nebraska", [
    mail(ON_E, "Neb. Rev. Stat. § 32-950", "Must be received by the close of polls on Election Day."),
    uoc(ON_E, "Neb. Rev. Stat. §32-939.02, 32-947", "Must be received by the close of polls on Election Day."),
    ev("county_canvass", "County abstract to SOS", "admin", ["E"], ab("third Monday after election day"), "Neb. Rev. Stat. § 32-1035", CAN, "Third Monday after election. (Neb. Rev. Stat. § 32-1035)"),
    ev("state_canvass", "Board of State Canvassers", "admin", ["county_canvass"], ab("fourth Monday after election day"), "Neb. Rev. Stat. § 32-1037", CAN,
       "Fourth Monday after election. Neb. Rev. Stat. § 32-1037)", notes="Cert brief: 'Board may adjourn from day to day until all returns are received... Deadline for completion is not specified.'"),
    ev("recount_auto", "Automatic recount", "admin", ["state_canvass"], nodl("N/A"), "Neb. Rev. Stat. § 32-1119", REC, "1% or less of the votes received by the candidate who received the highest number of votes for the office if more than 500 total votes were cast ... | N/A", cond="margin <= 1%"),
    ev("governor_certificate", "Certificates of election delivered", "admin", ["state_canvass"], off(40, sem="within_after"), "Neb. Rev. Stat. § 32-1040", CERT,
       "Certificates of election must be prepared and delivered within 40 days of the election (Neb. Rev. Stat. § 32-1040).",
       notes="Certificate of election (not necessarily the governor's § 5 certificate of ascertainment); E+40 > E+36."),
], changes=[{"act": "LB 1075", "year": 2026, "summary": "County officials must submit official results by third Monday after election (Ballotpedia News).", "citation": "Neb. Rev. Stat. § 32-1035"}],
  oq=["PRIORITY spot-check §§ 32-1037, 32-1040 (E+40 certificate; no state canvass completion deadline).",
      "Presidential-elector contest: NCSL lists state officers (within 40 days, § 32-1102) and subdivisions; electors none found."])

S["NJ"] = state("NJ", "New Jersey", [
    mail(6, "N.J. Rev. Stat. § 19:63-22", "Must be received within 144 hours (six days) of the close of the polls if postmarked on or before Election Day."),
    uoc(6, "N.J. Rev. Stat. §19:59-11", "Must be received within 144 hours (six days) of the close of polls on Election Day if postmarked by Election Day."),
    ev("county_canvass", "County board canvass", "admin", ["uocava_receipt"], off(15, sem="on_nth_day_after"), "N.J. Rev. Stat. § 19:19-1", CAN, "15 days after the election. (N.J. Rev. Stat. § 19:19-1)"),
    ev("state_canvass", "Board of State Canvassers", "admin", ["county_canvass"], off(30), "N.J. Rev. Stat. § 19:21-1", CAN, "No later than 30 days after the election. (N.J. Rev. Stat. § 19:21-1)"),
    ev("contest_file", "Contest petition", "party", ["E"], off(32), "N.J. Rev. Stat. § 19:29-3", CON,
       "Not later than 32 days after the election, ... Any petition of contest may be filed within 12 days after the results of a recount are determined or announced. (N.J. Rev. Stat. § 19:29-3)"),
    GOV_NONE(),
], oq=["Spot-check § 19:21-1 (E+30) and § 19:29-3 (contest to E+32, or 12 days after recount).", "Requested recount (§ 19:28-1): window not found.", "Contest decision deadline: none found."])

S["NM"] = state("NM", "New Mexico", [
    mail(ON_E, "N.M. Stat. Ann. § 1-6-10(B)", "Must be received by 7 p.m. on Election Day."),
    uoc(ON_E, "N.M. Stat. Ann. §1-6B-8, 1-6-10", "Must be received by the close of polls on Election Day."),
    ev("county_canvass", "County canvassing board", "admin", ["E"], off(13), "N.M. Stat. Ann. § 1-13-2(B), 1-13-13", CAN,
       "Within 10 days after the election. (N.M. Stat. Ann. § 1-13-2(B)) or not later than 13 days after the election for counties over 150,000 population. (N.M. Stat. Ann. § 1-13-13)"),
    ev("state_canvass", "State canvassing board declares results", "admin", ["county_canvass"], ab("third Tuesday after election day"), "N.M. Stat. Ann. § 1-13-15", CAN, "Third Tuesday after the election. (N.M. Stat. Ann. § 1-13-15)"),
    ev("recount_auto", "Automatic recount", "admin", ["state_canvass"], nodl("within 10 days after receiving a request for or notice of automatic recount"), "N.M. Stat. Ann. § 1-14-24, § 1-14-16", REC,
       "Less than 0.25% of the total votes cast in the election for a federal or statewide office ... | Within 10 days after receiving a request for or notice of automatic recount.", cond="margin < 0.25% (federal/statewide)"),
    ev("governor_certificate", "Certificates of election issued", "admin", ["state_canvass"], off(31, sem="on_nth_day_after"), "N.M. Stat. Ann. § 1-13-16(B)", CERT,
       "Certificates of election for all candidates must be issued upon approval of the state's canvassing board, but no earlier than the 31st day after the election (N.M. Stat. Ann. § 1-13-16(B)).",
       notes="'No earlier than' -- a floor, not a deadline."),
    ev("contest_file", "Contest filed", "party", ["governor_certificate"], off(30, anchor="governor_certificate"), "N.M. Stat. Ann. §1-14-3", CON, "No later than 30 days after the issuance of the certificate of election. (N.M. Stat. Ann. §1-14-3)"),
], oq=["Spot-check § 1-13-16(B) (certificates not before E+31) and presidential-specific provisions (ch. 1-15).", "Contest window reaches E+61+; decision deadline none found."])

S["ND"] = state("ND", "North Dakota", [
    mail(ON_E, "N.D. Cent. Code § 16.1-07-09, 16.1-15-25", "Must be received by the close of polls on Election Day."),
    uoc(off(12), "N.D. Cent. Code §16.1-07-24", "Must be received by the day before the canvassing board meeting if postmarked the day before Election Day. County canvassing boards meet on the 13th day following the election."),
    ev("county_canvass", "County canvass", "admin", ["uocava_receipt"], off(13), "N.D. Cent. Code § 16.1-15-25", CAN, "Before 4 p.m. on the 13th day after the election. (N.D. Cent. Code § 16.1-15-25)"),
    ev("state_canvass", "State canvassing board", "admin", ["county_canvass"], off(20), "N.D. Cent. Code § 16.1-15-35, 16.1-15-38", CAN,
       "Board meets no later than 17 days after election. (N.D. Cent. Code § 16.1-15-35); may adjourn for up to three days. (N.D. Cent. Code § 16.1-15-38)", notes="17 + 3 = E+20."),
    ev("recount_auto", "Automatic recount (statewide)", "admin", ["state_canvass"], off(18, anchor="state_canvass", sem="within_after"), "N.D. Cent. Code § 16.1-16-01", REC,
       "General: 0.5% or less of highest vote cast for that office. ... Recounts of state legislative races must be held within 11 days of the completion of the state canvass, and within 18 days for statewide races.", cond="margin <= 0.5%"),
    ev("elector_proclamation", "Governor proclaims presidential electors", "admin", ["state_canvass"], off(10, anchor="state_canvass", sem="within_after"), "N.D. Cent. Code § 16.1-14-03", CERT,
       "Presidential electors: Within 10 days after the state canvassing board completes the canvass of the votes cast for presidential electors, the governor shall declare by proclamation the names of the persons who have received the highest number of votes", pres=True),
    ev("contest_file", "Notice of contest filed with governor", "party", ["elector_proclamation"], off(10, anchor="elector_proclamation", sem="within_after"), "N.D. Cent. Code § 16.1-14-09", CON,
       "Must be filed by 4 p.m. on the 10th day after the governor’s proclamation of the vote. (N.D. Cent. Code § 16.1-14-09)", pres=True),
    ev("contest_hearing", "Contest hearing", "court", ["contest_file"], off(15, anchor="contest_file"), "N.D. Cent. Code § 16.1-14-10", CON,
       "The time fixed for the hearing must be not less than three and not more than 15 days from the filing of the petition, but no completion deadline is specified.", pres=True),
    ev("governor_certificate", "Governor transmits certificates of election to electors", "admin", ["contest_file"], nodl("after the 10-day contest period expires; no outer deadline"), "N.D. Cent. Code § 16.1-14-03", CERT,
       "If the election of such persons has not been contested by notice of contest having been filed with the governor within 10 days after the date of such proclamation, then such persons must be deemed elected, and the governor shall transmit to each person so chosen a certificate of election", pres=True),
], worst="Compilation chain: state canvass E+20 -> proclamation E+30 -> contest window E+40 -> certificate after E+40; hearing up to 15 days after filing (E+55). Statewide recount within 18 days of state canvass (E+38). All later than E+36.",
  oq=["PRIORITY spot-check ch. 16.1-14 (§§ 16.1-14-03, -09, -10) and § 16.1-16-01: chain exceeds E+36."])

S["OK"] = state("OK", "Oklahoma", [
    mail(ON_E, "Okla. Stat. tit. 26, § 14-104", "Must be received by 7 p.m. on Election Day."),
    uoc(ON_E, "Okla. Stat. tit. 26, §14-145, 14-147", "Must be received by 7 p.m. on Election Day."),
    ev("county_canvass", "County certification", "admin", ["E"], ab("Friday after election day (5 p.m.)"), "26 Okla. Stat. § 8-108", CAN, "By 5 p.m. on the Friday following the election, if no contest has been filed. (26 Okla. Stat. § 8-108)"),
    ev("state_canvass", "State Election Board certification", "admin", ["county_canvass"], ab("Tuesday after election day (after 5 p.m.)"), "Okla. Stat. tit. 26, § 7-136", CERT,
       "After 5 p.m. on the Tuesday next succeeding the election (Okla. Stat. tit. 26, § 7-136).",
       notes="NCSL canvass table instead gives 'By 5 p.m. on the Friday following the election, if no contest has been filed. (26 Okla. Stat. § 8-108)' for the state deadline."),
    ev("contest_file", "Contest / recount petition", "party", ["E"], ab("Friday after election day (5 p.m.)"), "26 Okla. Stat. Ann. § 8-109", CON, "By 5 p.m. on the Friday next following the election. (26 Okla. Stat. Ann. § 8-109) | Not specified"),
    GOV_NONE(),
], conflicts=[{"description": "NCSL canvass table gives the same Friday deadline for county and state; NCSL certification brief and NASS give state certification on the Tuesday after the election (§ 7-136).",
               "citations": ["26 Okla. Stat. § 8-108", "26 Okla. Stat. § 7-136"], "quotes": ["By 5 p.m. on the Friday following the election, if no contest has been filed.", "After 5 p.m. on the Tuesday next succeeding the election"]}],
  oq=["Spot-check 26 O.S. §§ 7-136, 8-108, 8-109.", "Contest decision deadline: none found."])

S["OR"] = state("OR", "Oregon", [
    mail(7, "Or. Rev. Stat. § 253.070", "Must be received within seven days of the election if postmarked on or before Election Day."),
    uoc(7, "Or. Rev. Stat. §253.585, 253.070", "Must be received within seven days of the election if postmarked by Election Day."),
    ev("county_canvass", "County clerk certifies", "admin", ["uocava_receipt"], off(27), "Or. Rev. Stat. § 254.545(3)", CAN, "Not later than the 27th day after the election. (Or. Rev. Stat. § 254.545(3))"),
    ev("state_canvass", "SOS canvass, certificates, proclamation", "admin", ["county_canvass"], off(30), "Or. Rev. Stat. § 254.555(2)", CAN, "Not later than the 30th day after the election. (Or. Rev. Stat. § 254.555(2))"),
    ev("recount_auto", "Automatic recount", "admin", ["state_canvass"], nodl("N/A"), "Or. Rev. Stat. § 258.280", REC, "Tie vote, or not more than 0.2% of the total votes for both candidates. | N/A", cond="margin <= 0.2% or tie"),
    ev("contest_file", "Contest petition", "party", ["E"], off(40), "Or. Rev. Stat. § 258.036", CON, "no later than the 40th day after the election or the seventh day after the completion of a recount. (Or. Rev. Stat. § 258.036)"),
    GOV_NONE(),
], conflicts=[{"description": "County deadline: NCSL 27th day; NASS (Oct 2024) 20th day.", "citations": ["Or. Rev. Stat. § 254.545"], "quotes": ["Not later than the 27th day after the election.", "no later than the 20th day after the election"]}],
  oq=["Spot-check ORS 254.545, 254.555, 258.036 and any presidential-elector provision (ORS ch. 248).", "Contest decision deadline: none found; contest filing to E+40."])

S["RI"] = state("RI", "Rhode Island", [
    mail(ON_E, "R.I. Gen. Laws § 17-20-8", "Must be received by 8 p.m. on Election Day."),
    uoc(7, "R.I. Gen. Laws § 17-20-16", "General election: Must be received by 4 p.m. on the seventh day following a general election."),
    ev("state_canvass", "State Board tabulation and certification", "admin", ["uocava_receipt"], nodl("with all reasonable expedition"), "R.I. Gen. Laws § 17-22-1, 17-22-6", CERT,
       "No deadline specified. The state board commences the tabulating and certification process at 8 p.m. on election day with mail ballots ... and shall continue and complete the tabulation \"with all reasonable expedition\" (R.I. Gen. Laws § 17-22-1)."),
    ev("recount_request", "Recount petition", "party", ["E"], off(7), "R.I. Gen. Laws § 17-19-36", CERT,
       "shall issue no certificates of election until the time for filing petitions for recounts. (seven days after the election) has expired",
       notes="NCSL 2025 enactments summary (seen only via search result) reportedly extended the candidate recount window to nine days; not verified."),
    ev("contest_file", "Contest petition", "party", ["E"], off(7, sem="within_after"), "R.I. Gen. Laws §17-19-36", CON, "A petition must be filed within 7 days after the election. (R.I. Gen. Laws §17-19-36) | Not specified"),
    GOV_NONE(),
], oq=["Spot-check §§ 17-22-1, 17-19-36/37 (no deadline; possible 2025 change to 9 days).",
       "NCSL canvass table cites 'R.I. Gen. Laws § 660:26' (a New Hampshire cite) for RI state deadline -- compilation error."])

S["SC"] = state("SC", "South Carolina", [
    mail(ON_E, "S.C. Code Ann. § 7-15-420", "Must be received by the close of polls on Election Day."),
    uoc(off(2), "S.C. Code Ann. §7-15-700", "Must be received by close of business on the business day before the county canvass. The county canvass is conducted on the Friday after the election."),
    ev("county_canvass", "County board statements to State Board", "admin", ["uocava_receipt"], ab("Saturday after election day (noon)"), "S.C. Code Ann. §7-17-20", CAN, "No later than noon on Saturday following election. (S.C. Code Ann. §7-17-20)"),
    ev("state_canvass", "Board of State Canvassers (presidential electors)", "admin", ["county_canvass"], off(15), "S.C. Code Ann. §7-17-220, 7-17-230", CAN,
       "Board convenes within 10 days of election. (S.C. Code Ann. §7-17-220); may adjourn up to five days to await presidential elector returns, or 15 days for other offices. (S.C. Code Ann. § 7-17-230)", pres=True),
    ev("recount_auto", "Automatic recount", "admin", ["state_canvass"], nodl("N/A"), "S.C. Code § 7-17-280", REC, "Less than 1% of total votes cast for the office. | N/A", cond="margin < 1%"),
    ev("contest_file", "Protest/contest filed", "party", ["state_canvass"], off(5, anchor="state_canvass"), "S.C. Code Ann. § 7-17-260", CON,
       "Protests and contests arising from elections for federal and state officers ... must be filed by noon not more than five days after the canvass for that office. (S.C. Code Ann. § 7-17-260)"),
    ev("contest_hearing", "Protest hearing", "admin", ["contest_file"], off(25, anchor="contest_file"), "S.C. Code Ann. § 7-17-270", CON,
       "Must be heard not earlier than the fifth day or later than the 25th day following receipt of the protest. No end date is specified. (S.C. Code Ann. § 7-17-270)"),
    GOV_NONE(),
], worst="Compilation chain: state canvass E+15 -> protest E+20 -> hearing up to E+45; no decision deadline.",
  oq=["PRIORITY spot-check §§ 7-17-230, 7-17-260, 7-17-270 (protest hearing can reach ~E+45) and any presidential-elector protest provision.",
      "NASS says county canvass 'no later than the Friday after the election'; NCSL says noon Saturday."])

S["SD"] = state("SD", "South Dakota", [
    mail(ON_E, "S.D. Codified Laws Ann. §12-19-12", "Must be received by the close of polls on Election Day."),
    uoc(ON_E, "S.D. Codified Laws §12-4-4.5, 12-19-12", "Must be received by the close of polls on Election Day."),
    ev("county_canvass", "County canvass", "admin", ["E"], off(6, sem="within_after"), "S.D. Codified Laws § 12-20-36", CAN, "Within six calendar days after the election. (S.D. Codified Laws § 12-20-36)"),
    ev("state_canvass", "State Canvassing Board", "admin", ["county_canvass"], off(17), "S.D. Codified Laws §12-20-47", CAN,
       "Board convenes within seven days after the election; may adjourn up to 10 days to await county returns (S.D. Codified Laws §12-20-47)", notes="7 + 10 = E+17. Board reconvenes after any recount (§ 12-21-39)."),
    ev("recount_request", "Presidential recount petition", "party", ["state_canvass"], nodl("window not found"), "S.D. Codified Laws § 12-21-8 to 12-21-15", REC,
       "The chairman of the central committee of a state political party or any two or more candidates for presidential elector may file for a recount when the margin does not exceed 0.25%.", pres=True, cond="margin <= 0.25%"),
    ev("contest_file", "Contest", "party", ["state_canvass"], off(10, anchor="state_canvass", sem="within_after"), "S.D. Codified Laws Ann. § 12-22-5", CON,
       "Must be initiated within 10 days after the completion of the canvass, or within five days after the announcement of the result of any recount. (S.D. Codified Laws Ann. § 12-22-5)"),
    GOV_NONE(),
], oq=["Recount: recount board convenes 9 a.m. second Monday after petition filed (§ 12-21-20); completion deadline none found.", "Contest decision deadline: none found."])

S["TN"] = state("TN", "Tennessee", [
    mail(ON_E, "Tenn. Code Ann. § 2-6-304", "Must be received by the close of polls on Election Day."),
    uoc(ON_E, "Tenn. Code Ann. §2-6-502", "Must be received by the close of polls on Election Day."),
    ev("county_canvass", "County election commissions certify", "admin", ["E"], ab("third Monday after election day"), "Tenn. Code Ann. § 2-8-101", CAN, "No later than the third Monday after the election. (Tenn. Code Ann. § 2-8-101)"),
    ev("state_canvass", "Governor, SOS, AG compare returns and declare", "admin", ["county_canvass"], nodl("as soon as the returns are received"), "Tenn. Code Ann. § 2-8-110(a)", CERT,
       "The governor, secretary of state and attorney general shall meet as soon as the returns are received to calculate and compare election results to declare the elected candidates (Tenn. Code Ann. § 2-8-110(a))."),
    ev("contest_file", "Presidential-elector contest filed", "party", ["E"], off(10, sem="within_after"), "Tenn. Code Ann. § 2-17-103", CON, "Must be filed within 10 days of the election. (Tenn. Code Ann. § 2-17-103)", pres=True),
    ev("contest_decision", "Presidential electors tribunal decides", "admin", ["contest_file"], ab("day before last day of November"), "Tenn. Code Ann. § 2-17-103", CON,
       "Shall be decided finally before the last day of November by the presidential electors tribunal composed of the governor, secretary of state and attorney general and reporter. (Tenn. Code Ann. § 2-17-103)", pres=True),
    GOV_NONE(),
], oq=["Spot-check §§ 2-8-110, 2-17-103 (absolute date). Recount only by court/legislature/tribunal (§ 2-17-117)."])

S["UT"] = state("UT", "Utah", [
    mail(ON_E, "Utah Code Ann. § 20A-3a-204", "Must be received by 8 p.m. on Election Day.", "HB 300 (2025)."),
    uoc(off(13, unit="calendar"), "Utah Code Ann. §§ 20A-16-404, 20A-16-408, 20A-4-301", "Ballots must be received by an election officer by 8 p.m. or sent by 12:01 am (voter’s local time) on Election Day and received by the business day before the canvass deadline, which is 14 days after the election.",
        "Business day before E+14; E+13 when E+13 is a business day."),
    ev("county_canvass", "Board of county canvassers", "admin", ["uocava_receipt"], off(14), "Utah Code Ann. § 20A-4-301", CAN, "No later than 14 days after the election. (Utah Code Ann. § 20A-4-301)"),
    ev("state_canvass", "State board of canvassers", "admin", ["county_canvass"], ab("fourth Monday of November (noon)"), "Utah Code Ann. § 20A-4-306", CAN, "Fourth Monday of Nov. at noon. (Utah Code Ann. § 20A-4-306)"),
    ev("recount_auto", "Automatic recount (tie)", "admin", ["state_canvass"], off(10, anchor="state_canvass"), "Utah Code Ann. § 20A-4-401", REC,
       "Tie vote. | No later than 10 days after the board of canvassers certifies vote totals.", cond="tie vote"),
    ev("contest_file", "Contest filed", "party", ["state_canvass"], off(40, anchor="state_canvass", sem="within_after"), "Utah Code Ann. § 20A-4-403", CON, "Must be filed within 40 days after the canvass. (Utah Code Ann. § 20A-4-403)"),
    GOV_NONE(),
], changes=[{"act": "HB 300", "year": 2025, "summary": "Mail ballots must be received by 8 p.m. Election Day (NCSL).", "citation": "Utah Code § 20A-3a-204"}],
  oq=["Spot-check §§ 20A-4-306, 20A-4-401, 20A-4-403 (absolute date; contest window 40 days after canvass).",
      "NCSL contest table lists 'No later than 5 p.m. seven days after the canvass is completed. (§ 20A-4-401(4)(b)(ii))' as the contest conclusion deadline; this cite is in the recount section and likely refers to the recount request -- check.",
      "Requested recount: margin <= 0.25% (§ 20A-4-401)."])

S["VT"] = state("VT", "Vermont", [
    mail(ON_E, "Vt. Stat. Ann. tit. 17, § 2543", "Must be received by the close of polls on Election Day."),
    uoc(ON_E, "Vt. Stat. Ann. tit. 17, §2539", "Must be received by the close of polls on Election Day."),
    ev("county_canvass", "Town clerk returns", "admin", ["E"], off(2), "Vt. Stat. Ann. tit. 17, § 2588", CAN, "48 hours after polls close. (Vt. Stat. Ann. tit. 17, § 2588)"),
    ev("state_canvass", "State canvassing committee", "admin", ["county_canvass"], nodl("convenes one week after election; no completion deadline"), "Vt. Stat. Ann. tit. 17, § 2592", CAN,
       "Board convenes at 10 a.m. one week after the election; no deadline for completion is specified. (Vt. Stat. Ann. tit. 17, § 2592)"),
    ev("contest_file", "Contest complaint", "party", ["E"], off(15, sem="within_after"), "Vt. Stat. Ann. tit. 17, § 2603", CON,
       "Complaints must be filed with a superior court within 15 days of election, or if there is a recount, within 10 days after court issues judgment on recount. (Vt. Stat. Ann. tit. 17, § 2603)"),
    GOV_NONE(),
], oq=["Spot-check § 2592 (no completion deadline) and recount § 2601 (margin <= 2%; window not found).", "Contest decision deadline: none found."])

S["WA"] = state("WA", "Washington", [
    mail(20, "Wash. Rev. Code § 29A.40.091, 29A.60.190", "Must be received no later than the day before certification, which is 21 days after a general election ... if postmarked on or before Election Day."),
    uoc(20, "Wash. Rev. Code §29A.40.091", "Ballots must be received no later than the day before certification, which is 21 days after a general election and 14 days after a primary."),
    ev("county_canvass", "County canvassing board certifies", "admin", ["uocava_receipt"], off(21), "Wash. Rev. Code § 29A.60.190", CAN, "Not later than 21 days after the election. (Wash. Rev. Code § 29A.60.190)"),
    ev("state_canvass", "SOS canvass and certification", "admin", ["county_canvass"], off(30), "Wash. Rev. Code § 29A.60.250", CAN, "Not later than the 30th day after the election. (Wash. Rev. Code § 29A.60.250)"),
    ev("recount_auto", "Mandatory recount", "admin", ["state_canvass"], nodl("N/A"), "Wash. Rev. Code § 29A.64.021", REC, "Less than 2,000 votes and also less than 0.5% of the total number of votes cast for both candidates. | N/A", cond="margin < 2,000 and < 0.5%"),
    ev("contest_file", "Contest filed", "party", ["state_canvass"], off(10, anchor="state_canvass"), "Wash. Rev. Code § 29A.68.013", CON, "No later than 10 days following the official certification of the election. (Wash. Rev. Code § 29A.68.013)"),
    GOV_NONE(),
], worst="Compilation: state certification E+30; mandatory recount with no completion deadline; contest to E+40.",
  oq=["PRIORITY spot-check RCW 29A.60.250, 29A.64 (recount timing) and any presidential-elector provision (RCW 29A.56.320 ff.).", "Contest decision deadline: none found."])

S["WV"] = state("WV", "West Virginia", [
    mail(off(5), "W. Va. Code § 3-3-5, § 3-5-17", "Must be received before the canvass (which begins on the fifth day after the election) if postmarked on or before Election Day.", "Fifth day excluding Sundays (NCSL UOCAVA row)."),
    uoc(off(5), "W. Va. Code §3-3-5", "Must be received by the hour before county canvass starts if postmarked by Election Day. The canvass begins on the fifth day after Election Day, excluding Sundays."),
    ev("county_canvass", "County commissions certify and transmit", "admin", ["uocava_receipt"], off(30), "W. Va. Code § 3-6-11", CAN, "30 days from the election. (W. Va. Code § 3-6-11)",
       notes="Cert brief: 'Certificates must be transmitted ... within 30 days of the election, or if there is a recount, within 30 days of the completion of the recount. (W. Va. Code § 3-6-11)'"),
    ev("state_canvass", "Governor ascertains and proclaims", "admin", ["county_canvass"], nodl("not specified"), "W. Va. Code § 3-6-11", CERT,
       "For presidential electors and members of Congress: After receiving results from county commissioners within 30 days after the election, the governor ascertains who is elected and makes a proclamation thereof (W. Va. Code §3-6-11).", pres=True),
    ev("contest_file", "Contest notice", "party", ["county_canvass"], off(10, anchor="county_canvass"), "W. Va. Code § 3-7-1", CON, "Contestant must give notice to the person whose election is contested within 10 days after the election is certified (W. Va. Code § 3-7-1)"),
    GOV_NONE(),
], oq=["PRIORITY spot-check W. Va. Code §§ 3-6-9, 3-6-11 (county deadline E+30 or 30 days after recount; no state deadline).", "Recount request window (§ 3-6-9): none found.", "Contest decision deadline: none found."])

S["WY"] = state("WY", "Wyoming", [
    mail(ON_E, "Wyo. Stat. § 22-9-119", "Must be received by the close of polls on Election Day."),
    uoc(ON_E, "Wyo. Stat. §22-9-119", "Must be received by the close of polls on Election Day."),
    ev("county_canvass", "County canvassing board", "admin", ["E"], ab("first Friday after election day"), "Wyo. Stat. § 22-16-103", CAN, "First Friday following the election. (Wyo. Stat. § 22-16-103)"),
    ev("state_canvass", "State canvassing board", "admin", ["county_canvass"], ab("second Wednesday after election day"), "Wyo. Stat. § 22-16-118", CAN,
       "Board convenes no later than the second Wednesday after the election; no deadline for completion is specified. (Wyo. Stat. § 22-16-118)"),
    ev("recount_auto", "Automatic recount", "admin", ["state_canvass"], nodl("N/A"), "Wyo. Stat. § 22-16-109", REC, "... less than 1% of the number of votes cast for the winning candidate receiving the least number of votes. | N/A", cond="margin < 1%"),
    ev("contest_file", "Contest (presidential electors)", "party", ["state_canvass"], off(5, anchor="state_canvass", sem="within_after"), "Wyo. Stat. § 22-17-114", CON,
       "Within five days of certification of the results by the state canvassing board. (Wyo. Stat. § 22-17-114)", pres=True),
    GOV_NONE(),
], oq=["Spot-check § 22-16-118 (absolute date, no completion deadline) and § 22-17-114.", "Contest decision deadline: none found."])

if __name__ == "__main__":
    out = sys.argv[1]
    for k, v in S.items():
        p = os.path.join(out, k + ".json")
        with open(p, "w") as f:
            json.dump(v, f, indent=2, ensure_ascii=False)
    print(len(S), "files written")
