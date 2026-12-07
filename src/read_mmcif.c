#include "../headers/read_mmcif.h"

static const char *ST_keep_hetatm[] = {

    "HEA", "HBI", "BIO", "CFM", "CLP", "FES", "F3S", "FS3", "FS4", "BPH",
    "BPB", "BCL", "BCB", "COB", "ZN", "FEA", "FEO", "H4B", "BH4", "BHS",
    "HBL", "THB", "DDH", "DHE", "HAS", "HDD", "HDM", "HEB", "HEC", "HEO",
    "HES", "HEV", "MHM", "SRM", "VER", "1FH", "2FH", "HC0", "HC1", "HF3",
    "HF5", "NFS", "OMO", "PHF", "SF3", "SF4", "CFM", "CFN", "CLF", "CLP",
    "CN1", "CNB", "CNF", "CUB", "CUM", "CUN", "CUO", "F3S", "FES", "FS2",
    "FS3", "FS4", "FSO", "FSX", "PHO", "BH1", "CHL", "CL1", "CL2", "CLA",
    "CCH", "CFO", "FE2", "FCI", "FCO", "FDC", "FEA", "FEO", "FNE", "HIF",
    "OFO", "PFC", "HE5", "BAZ", "BOZ", "FE", "HEM", "HCO", "1CP", "CLN",
    "COH", "CP3", "DEU", "FDD", "FDE", "FEC", "FMI", "HE5", "HEG", "HIF",
    "HNI", "MMP", "MNH", "MNR", "MP1", "PC3", "PCU", "PNI", "POR", "PP9",
    "MSE", "HIE", "HID", "HIP", "ACE", "FAD", "OEH", "NME", "PTH", "NDP",
    "NAD", "004", "00B", "00C", "00E", "00O", "01N", "01W", "02A", "02I", "02K", "02L", "02O", "02V", "02Y", "037", "03E", "03Y", "04R", "04U", "04V", "04X", "05N", "060", "07O", "08M", "08P", "0A", "0A0", "0A1", "0A2", "0A8", "0A9", "0AA", "0AB", "0AC", "0AD", "0AF", "0AH", "0AK", "0AM", "0AP", "0AR", "0AU", "0AV", "0AZ", "0BN", "0C", "0CS", "0DA", "0DC", "0DG", "0DT", "0E5", "0EA", "0EH", "0FL", "0G", "0G5", "0GG", "0KZ", "0LF", "0QL", "0QZ", "0R8", "0RJ", "0SP", "0TD", "0TH", "0TS", "0U", "0U1", "0UH", "0UZ", "0W6", "0WZ", "0X9", "0XL", "0XO", "0XQ", "0Y8", "0Y9", "10C", "11Q", "11W", "125", "126", "127", "128", "12A", "12L", "12X", "12Y", "13E", "143", "175", "18M", "18Q", "192", "193", "19W", "1AC", "1AP", "1C3", "1CC", "1DP", "1E3", "1FC", "1G2", "1G3", "1G8", "1JM", "1L1", "1MA", "1ME", "1MG", "1MH", "1OP", "1PA", "1PI", "1PR", "1RN", "1SC", "1TL", "1TQ", "1TW", "1TX", "1TY", "1U8", "1VR", "1W5", "1WA", "1X6", "1XW", "200", "22G", "23F", "23P", "23S", "28J", "28X", "2AD", "2AG", "2AO", "2AR", "2AS", "2AT", "2AU", "2BD", "2BT", "2BU", "2CO", "2DA", "2DF", "2DM", "2DO", "2DT", "2EG", "2FE", "2FI", "2FM", "2GF", "2GT", "2HF", "2IA", "2JC", "2JF", "2JG", "2JH", "2JJ", "2JN", "2JU", "2JV", "2KK", "2KP", "2KZ", "2L5", "2L6", "2L8", "2L9", "2LA", "2LF", "2LT", "2LU", "2MA", "2MG", "2ML", "2MR", "2MT", "2MU", "2NT", "2OM", "2OR", "2OT", "2P0", "2PI", "2PR", "2QD", "2QY", "2QZ", "2R1", "2R3", "2RA", "2RX", "2SA", "2SG", "2SI", "2SO", "2ST", "2TL", "2TY", "2VA", "2XA", "2YC", "2YF", "2YG", "2YH", "2YJ", "2ZC", "30F", "30V", "31H", "31M", "31Q", "32L", "32S", "32T", "33S", "33W", "33X", "34E", "35Y", "3A5", "3AH", "3AR", "3AU", "3BY", "3CF", "3CT", "3DA", "3DR", "3EG", "3FG", "3GA", "3GL", "3K4", "3MD", "3ME", "3MU", "3MY", "3NF", "3O3", "3PM", "3PX", "3QN", "3TD", "3TY", "3WS", "3X9", "3XH", "3YM", "3ZH", "3ZL", "3ZO", "41H", "41Q", "432", "45W", "47C", "4AC", "4AF", "4AK", "4AR", "4AW", "4BF", "4CF", "4CG", "4CY", "4D4", "4DB", "4DP", "4DU", "4F3", "4FB", "4FW", "4GC", "4GJ", "4HH", "4HJ", "4HL", "4HT", "4IK", "4IN", "4J2", "4KY", "4L0", "4L8", "4LZ", "4M8", "4MF", "4NT", "4NU", "4OC", "4OP", "4OU", "4OV", "4PC", "4PD", "4PE", "4PH", "4SC", "4SU", "4TA", "4U3", "4U7", "4WQ", "50L", "50N", "56A", "574", "5A6", "5AA", "5AB", "5AT", "5BU", "5CF", "5CG", "5CM", "5CS", "5CW", "5DW", "5FA", "5FC", "5FQ", "5FU", "5GG", "5HC", "5HM", "5HP", "5HT", "5HU", "5IC", "5IT", "5IU", "5JO", "5MC", "5MD", "5MU", "5NC", "5OC", "5OH", "5PC", "5PG", "5PY", "5R5", "5SE", "5UA", "5X8", "5XU", "5ZA", "62H", "63G", "63H", "64T", "68Z", "6CL", "6CT", "6CW", "6E4", "6FC", "6FL", "6FU", "6GL", "6HA", "6HB", "6HC", "6HG", "6HN", "6HT", "6IA", "6MA", "6MC", "6MI", "6MT", "6MZ", "6OG", "6PO", "70U", "7AT", "7BG", "7DA", "7GU", "7HA", "7JA", "7MG", "7MN", "81R", "81S", "823", "8AG", "8AN", "8AZ", "8FG", "8MG", "8OG", "8SP", "999", "9AT", "9DN", "9DS", "9NE", "9NF", "9NR", "9NV", "A", "A1P", "A23", "A2L", "A2M", "A34", "A35", "A38", "A39", "A3A", "A3P", "A40", "A43", "A44", "A47", "A5L", "A5M", "A5N", "A5O", "A66", "A6A", "A6C", "A6G", "A6U", "A7E", "A8E", "A9D", "A9Z", "AA3", "AA4", "AA6", "AAB", "AAR", "AB7", "ABA", "ABR", "ABS", "ABT", "AC5", "ACA", "ACB", "ACL", "AD2", "ADD", "ADX", "AE5", "AEA", "AEI", "AET", "AF2", "AFA", "AFF", "AFG", "AGD", "AGM", "AGQ", "AGT", "AHB", "AHH", "AHO", "AHP", "AIB", "AJE", "AKL", "ALA", "ALC", "ALM", "ALN", "ALO", "ALS", "ALT", "ALY", "AN6", "AN8", "AP7", "APH", "API", "APK", "APM", "APO", "APP", "AR2", "AR4", "ARG", "ARM", "ARO", "ARV", "AS", "AS2", "AS7", "AS9", "ASA", "ASB", "ASI", "ASK", "ASL", "ASM", "ASN", "ASP", "ASQ", "ASU", "ASX", "ATD", "ATL", "ATM", "AVC", "AVN", "AYA", "AYG", "AZH", "AZK", "AZS", "AZY", "B1F", "B1P", "B2N", "B3A", "B3E", "B3K", "B3L", "B3M", "B3Q", "B3S", "B3T", "B3U", "B3X", "B3Y", "B7C", "BB6", "BB7", "BB8", "BB9", "BBC", "BCS", "BCX", "BE2", "BFD", "BG1", "BGM", "BH2", "BHD", "BIF", "BIL", "BIU", "BJH", "BL2", "BMN", "BMP", "BMQ", "BMT", "BNN", "BOE", "BP5", "BPE", "BRU", "BSE", "BT5", "BTA", "BTC", "BTK", "BTR", "BUC", "BUG", "BYR", "BZG", "C", "C12", "C1T", "C1X", "C22", "C25", "C2L", "C2N", "C2S", "C31", "C32", "C34", "C36", "C37", "C38", "C3Y", "C42", "C43", "C45", "C46", "C49", "C4R", "C4S", "C5C", "C5L", "C66", "C6C", "C6G", "C99", "CAB", "CAF", "CAR", "CAS", "CAY", "CB2", "CBR", "CBV", "CCC", "CCL", "CCS", "CCY", "CDE", "CDV", "CDW", "CEA", "CFL", "CFY", "CFZ", "CG1", "CGA", "CGH", "CGU", "CGV", "CH", "CH6", "CH7", "CHG", "CHP", "CIR", "CJO", "CLB", "CLD", "CLE", "CLG", "CLH", "CLV", "CM0", "CME", "CMH", "CML", "CMR", "CMT", "CNG", "CNU", "CP1", "CPC", "CPI", "CQ1", "CQ2", "CQR", "CR0", "CR2", "CR5", "CR7", "CR8", "CRF", "CRG", "CRK", "CRO", "CRQ", "CRU", "CRW", "CRX", "CS0", "CS1", "CS3", "CS4", "CS8", "CSA", "CSB", "CSD", "CSE", "CSF", "CSH", "CSJ", "CSK", "CSL", "CSM", "CSO", "CSP", "CSR", "CSS", "CSU", "CSW", "CSX", "CSY", "CSZ", "CTE", "CTG", "CTH", "CTT", "CUC", "CUD", "CVC", "CWD", "CWR", "CX2", "CXM", "CY0", "CY1", "CY3", "CY4", "CYA", "CYF", "CYG", "CYJ", "CYM", "CYQ", "CYR", "CYS", "CYW", "CZ2", "CZO", "CZZ", "D00", "D11", "D1P", "D2T", "D3", "D33", "D3N", "D3P", "D4M", "D4P", "DA", "DA2", "DAB", "DAH", "DAL", "DAM", "DAR", "DAS", "DBB", "DBM", "DBS", "DBU", "DBY", "DBZ", "DC", "DC2", "DCG", "DCT", "DCY", "DDE", "DDG", "DDN", "DDX", "DDZ", "DFC", "DFF", "DFG", "DFI", "DFO", "DFT", "DG", "DG8", "DGH", "DGI", "DGL", "DGN", "DGP", "DHA", "DHI", "DHL", "DHN", "DHP", "DHU", "DHV", "DI", "DI7", "DI8", "DIL", "DIR", "DIV", "DJF", "DLE", "DLS", "DLY", "DM0", "DMH", "DMK", "DMT", "DN", "DNE", "DNG", "DNL", "DNP", "DNR", "DNS", "DNW", "DO2", "DOA", "DOC", "DOH", "DON", "DPB", "DPL", "DPN", "DPP", "DPQ", "DPR", "DPY", "DRM", "DRP", "DRT", "DRZ", "DSE", "DSG", "DSN", "DSP", "DT", "DTH", "DTR", "DTY", "DU", "DUZ", "DVA", "DXD", "DXN", "DYA", "DYG", "DYL", "DYS", "DZM", "E", "E1X", "ECC", "ECX", "EDA", "EDC", "EDI", "EFC", "EHG", "EHP", "EIT", "ELY", "EME", "ENA", "ENP", "ENQ", "ESB", "ESC", "EXC", "EXY", "EYG", "EYS", "F2F", "F2Y", "F3H", "F3M", "F3N", "F3O", "F3T", "F4H", "F5H", "F6H", "FA2", "FA5", "FAG", "FAI", "FAK", "FAX", "FB5", "FB6", "FCL", "FDG", "FDL", "FFD", "FFM", "FGA", "FGL", "FGP", "FH7", "FHL", "FHO", "FHU", "FIO", "FLA", "FLE", "FLT", "FME", "FMG", "FMU", "FNU", "FOE", "FOX", "FP9", "FPK", "FPR", "FRD", "FT6", "FTR", "FTY", "FVA", "FZN", "G", "G25", "G2L", "G2S", "G31", "G32", "G33", "G35", "G36", "G38", "G42", "G46", "G47", "G48", "G49", "G4P", "G7M", "G8M", "GAO", "GAU", "GCK", "GCM", "GDO", "GDP", "GDR", "GEE", "GF2", "GFL", "GFT", "GGL", "GH3", "GHC", "GHG", "GHP", "GHW", "GL3", "GLH", "GLJ", "GLM", "GLN", "GLQ", "GLU", "GLX", "GLY", "GLZ", "GMA", "GME", "GMS", "GMU", "GN7", "GNC", "GND", "GNE", "GOM", "GPL", "GRB", "GS", "GSC", "GSR", "GSS", "GSU", "GT9", "GU0", "GU1", "GU2", "GU4", "GU5", "GU8", "GU9", "GVL", "GX1", "GYC", "GYS", "H14", "H2U", "H5M", "HAC", "HAR", "HBN", "HCL", "HCM", "HCS", "HDP", "HEU", "HFA", "HG7", "HGL", "HGM", "HGY", "HHI", "HHK", "HIA", "HIC", "HIP", "HIQ", "HIS", "HIX", "HL2", "HLU", "HLX", "HM8", "HM9", "HMF", "HMR", "HN0", "HN1", "HNC", "HOL", "HOX", "HPC", "HPE", "HPQ", "HQA", "HR7", "HRG", "HRP", "HS8", "HS9", "HSE", "HSK", "HSL", "HSO", "HSV", "HT7", "HTI", "HTN", "HTR", "HTY", "HV5", "HVA", "HY3", "HYP", "HZP", "I", "I2M", "I4G", "I58", "I5C", "IAM", "IAR", "IAS", "IC", "ICY", "IEL", "IEY", "IG", "IGL", "IGU", "IIC", "IIL", "ILE", "ILG", "ILX", "IMC", "IML", "IOR", "IOY", "IPG", "IPN", "IRN", "IT1", "IU", "IYR", "IYT", "IZO", "JDT", "JJJ", "JJK", "JJL", "JLN", "JW5", "K1R", "KAG", "KBE", "KCR", "KCX", "KCY", "KFP", "KGC", "KNB", "KOR", "KPF", "KPI", "KPY", "KST", "KWS", "KYN", "KYQ", "L2A", "L3O", "L5P", "LA2", "LAA", "LAG", "LAL", "LAY", "LBY", "LC", "LCA", "LCC", "LCG", "LCH", "LCK", "LCX", "LDH", "LE1", "LED", "LEF", "LEH", "LEI", "LEM", "LET", "LEU", "LG", "LGP", "LGY", "LHC", "LHO", "LHU", "LKC", "LLO", "LLP", "LLY", "LLZ", "LM2", "LME", "LMF", "LMQ", "LMS", "LNE", "LNM", "LP6", "LPD", "LPG", "LPH", "LPL", "LPS", "LRK", "LSO", "LTA", "LTP", "LTR", "LVG", "LVN", "LWM", "LYF", "LYH", "LYM", "LYN", "LYO", "LYR", "LYS", "LYU", "LYV", "LYX", "LYZ", "M0H", "M1G", "M2G", "M2L", "M2S", "M30", "M3L", "M3O", "M4C", "M5M", "MA6", "MA7", "MAA", "MAD", "MAI", "MBQ", "MBZ", "MC1", "MCG", "MCL", "MCS", "MCY", "MD0", "MD3", "MD5", "MD6", "MDF", "MDH", "MDJ", "MDK", "MDO", "MDQ", "MDR", "MDU", "MDV", "ME0", "ME6", "MEA", "MED", "MEG", "MEN", "MEP", "MEQ", "MET", "MEU", "MF3", "MF7", "MFC", "MFT", "MG1", "MGG", "MGN", "MGQ", "MGV", "MGY", "MH1", "MH6", "MH8", "MHL", "MHO", "MHS", "MHU", "MHV", "MHW", "MIA", "MIR", "MIS", "MK8", "MKD", "ML3", "MLE", "MLL", "MLU", "MLY", "MLZ", "MM7", "MME", "MMO", "MMT", "MND", "MNL", "MNU", "MNV", "MOD", "MOZ", "MP4", "MP8", "MPH", "MPJ", "MPQ", "MRG", "MSA", "MSE", "MSL", "MSO", "MSP", "MT2", "MTR", "MTU", "MTY", "MV9", "MVA", "MYK", "MYN", "N", "N10", "N2C", "N4S", "N5I", "N5M", "N6G", "N7P", "N80", "N8P", "NA8", "NAL", "NAM", "NB8", "NBQ", "NC1", "NCB", "NCU", "NCX", "NCY", "NDF", "NDN", "NDU", "NEM", "NEP", "NF2", "NFA", "NHL", "NIY", "NKS", "NLB", "NLE", "NLN", "NLO", "NLP", "NLQ", "NLY", "NMC", "NMM", "NMS", "NMT", "NNH", "NOT", "NP3", "NPH", "NPI", "NR1", "NRG", "NRI", "NRP", "NRQ", "NSK", "NTR", "NTT", "NTY", "NVA", "NWD", "NYB", "NYC", "NYG", "NYM", "NYS", "NZC", "NZH", "O12", "O2C", "O2G", "OAD", "OAS", "OBF", "OBS", "OCS", "OCY", "ODP", "OEM", "OFM", "OGX", "OHI", "OHS", "OHU", "OIC", "OIM", "OIP", "OLD", "OLE", "OLT", "OLZ", "OMC", "OMG", "OMH", "OMT", "OMU", "OMX", "OMY", "OMZ", "ONE", "ONH", "ONL", "ORD", "ORN", "ORQ", "OSE", "OTB", "OTH", "OTY", "OXX", "OYL", "P", "P0A", "P1L", "P1P", "P2Q", "P2T", "P2U", "P2Y", "P3Q", "P4E", "P4F", "P5P", "P9G", "PAQ", "PAS", "PAT", "PBB", "PBF", "PBT", "PCA", "PCC", "PCE", "PCS", "PDD", "PDL", "PDU", "PDW", "PE1", "PEC", "PF5", "PFF", "PG1", "PG7", "PG9", "PGN", "PGP", "PGY", "PH6", "PH8", "PHA", "PHD", "PHE", "PHI", "PHL", "PIA", "PIV", "PLJ", "PM3", "PMT", "POM", "PPN", "PPU", "PPW", "PQ1", "PR3", "PR4", "PR5", "PR7", "PR9", "PRJ", "PRK", "PRN", "PRO", "PRQ", "PRR", "PRS", "PRV", "PSH", "PST", "PSU", "PSW", "PTH", "PTM", "PTR", "PU", "PUY", "PVH", "PVL", "PVX", "PXU", "PYA", "PYH", "PYL", "PYO", "PYX", "PYY", "QAC", "QBT", "QCS", "QDS", "QFG", "QIL", "QLG", "QMM", "QPA", "QPH", "QUO", "QV4", "R", "R1A", "R2P", "R2T", "R4K", "RBD", "RC7", "RCE", "RDG", "RE0", "RE3", "RGL", "RIA", "RMP", "RON", "RPC", "RSP", "RSQ", "RT", "RT0", "RTP", "RUS", "RVX", "RZ4", "S12", "S1H", "S2C", "S2D", "S2M", "S2P", "S4A", "S4C", "S4G", "S4U", "S6G", "S8M", "SAC", "SAH", "SAR", "SAY", "SBD", "SBL", "SC", "SCH", "SCS", "SCY", "SD2", "SD4", "SDE", "SDG", "SDH", "SDP", "SE7", "SEB", "SEC", "SEE", "SEG", "SEL", "SEM", "SEN", "SEP", "SER", "SET", "SFE", "SGB", "SHC", "SHP", "SHR", "SIB", "SIC", "SLL", "SLR", "SLZ", "SMC", "SME", "SMF", "SMP", "SMT", "SNC", "SNN", "SOC", "SOS", "SOY", "SPT", "SRA", "SRZ", "SSU", "STY", "SUB", "SUI", "SUN", "SUR", "SUS", "SVA", "SVV", "SVW", "SVX", "SVY", "SVZ", "SWG", "SXE", "SYS", "T", "T0I", "T0T", "T11", "T23", "T2S", "T2T", "T31", "T32", "T36", "T37", "T38", "T39", "T3P", "T41", "T48", "T49", "T4S", "T5O", "T5S", "T64", "T66", "T6A", "TA3", "TA4", "TAF", "TAL", "TAV", "TBG", "TBM", "TC1", "TCP", "TCQ", "TCR", "TCY", "TDD", "TDF", "TDY", "TED", "TEF", "TFE", "TFF", "TFO", "TFQ", "TFR", "TFT", "TGP", "TH5", "TH6", "THC", "THO", "THP", "THR", "THX", "THZ", "TIH", "TIS", "TLB", "TLC", "TLN", "TLY", "TMB", "TMD", "TNB", "TNR", "TNY", "TOQ", "TOX", "TP1", "TPC", "TPG", "TPH", "TPJ", "TPK", "TPL", "TPO", "TPQ", "TQI", "TQQ", "TQZ", "TRF", "TRG", "TRN", "TRO", "TRP", "TRQ", "TRW", "TRX", "TRY", "TS", "TS9", "TST", "TSY", "TT", "TTD", "TTI", "TTM", "TTQ", "TTS", "TX2", "TXY", "TY1", "TY2", "TY3", "TY5", "TY8", "TY9", "TYB", "TYI", "TYJ", "TYN", "TYO", "TYQ", "TYR", "TYS", "TYT", "TYU", "TYX", "TYY", "TZB", "TZO", "U", "U25", "U2L", "U2N", "U2P", "U2X", "U31", "U33", "U34", "U36", "U37", "U3X", "U8U", "UAL", "UAR", "UBD", "UBI", "UBR", "UCL", "UD5", "UDP", "UDS", "UF0", "UF2", "UFP", "UFR", "UFT", "UGY", "UM1", "UM2", "UMA", "UMS", "UMX", "UN1", "UN2", "UNK", "UOX", "UPE", "UPS", "UPV", "UR3", "URD", "URU", "URX", "US1", "US2", "US3", "US4", "US5", "USM", "UU4", "UU5", "UVX", "V3L", "VAD", "VAF", "VAH", "VAL", "VB1", "VDL", "VET", "VH0", "VLL", "VLM", "VMS", "VOL", "VR0", "WCR", "WFP", "WLU", "WPA", "WRP", "WVL", "X", "X2W", "X4A", "X9Q", "XAD", "XAE", "XAL", "XAR", "XCL", "XCN", "XCR", "XCS", "XCT", "XCY", "XDT", "XGA", "XGL", "XGR", "XGU", "XPB", "XPL", "XPR", "XSN", "XTF", "XTH", "XTL", "XTR", "XTS", "XTY", "XUA", "XUG", "XW1", "XX1", "XXA", "XXY", "XYG", "Y", "Y28", "Y5P", "YCM", "YCO", "YCP", "YG", "YNM", "YOF", "YPR", "YPZ", "YRR", "YTH", "YYA", "YYG", "Z", "Z01", "Z3E", "Z70", "ZAD", "ZAE", "ZAL", "ZBC", "ZBU", "ZBZ", "ZCL", "ZCY", "ZDU", "ZFB", "ZGL", "ZGU", "ZHP", "ZTH", "ZU0", "ZUK", "ZYJ", "ZYK", "ZZD", "ZZJ", "ZZU"};

static const int ST_nb_keep_hetatm = 1961; // 121

static molfile_plugin_t *api;

static int register_cb(void *v, vmdplugin_t *p)
{
    api = (molfile_plugin_t *)p;
    return 0;
}

/* Alternate location filter of the mmCIF reader, see altloc_is_first() in
   rpdb.c. Used by open_mmcif and read_mmcif, which must keep the same atoms. */
static int mmcif_first_altloc(s_altloc_filter *f, molfile_atom_t *a)
{
    return altloc_is_first(f, a->modelnumber, a->chain_auth, a->resid_auth,
                           a->insertion[0], a->resname, a->type, a->altloc[0]);
}

/* Copy an atom name of the molfile plugin (16 bytes) into s_atm.name: bounded,
   and always terminated. */
static void mmcif_copy_atom_name(s_atm *atom, const char *name)
{
    strncpy(atom->name, name, sizeof(atom->name) - 1);
    atom->name[sizeof(atom->name) - 1] = '\0';
}

/* Split a line of an mmCIF loop into its values, in place ('...' and "..."
   quote a value). Returns the number of values, at most max of them stored. */
static int mmcif_split_line(char *line, char **tokens, int max)
{
    int n = 0;
    char *p = line;

    while (*p)
    {
        while (*p == ' ' || *p == '\t' || *p == '\n' || *p == '\r')
            p++;
        if (!*p)
            break;
        if (*p == '\'' || *p == '"')
        {
            char quote = *p++;
            char *start = p;
            /* the closing quote is followed by a blank or by the end of the line */
            while (*p && !(*p == quote && (p[1] == '\0' || p[1] == ' ' || p[1] == '\t' || p[1] == '\n' || p[1] == '\r')))
                p++;
            if (n < max)
                tokens[n] = start;
            n++;
            if (*p)
                *p++ = '\0';
        }
        else
        {
            if (n < max)
                tokens[n] = p;
            n++;
            while (*p && *p != ' ' && *p != '\t' && *p != '\n' && *p != '\r')
                p++;
            if (*p)
                *p++ = '\0';
        }
    }
    return n;
}

/* The molfile plugin copies atom names into 16 bytes without checking their
   length: look for a longer name in the _atom_site loop before the plugin
   reads the file. Returns 1 (and prints an error) if there is one. */
static int mmcif_has_too_long_atom_name(FILE *f, const char *fpath)
{
    char line[2048];
    char *tokens[64];
    int ncol = 0, in_header = 0, in_data = 0, found = 0;
    int cols[2] = {-1, -1}; /* label_atom_id, auth_atom_id */
    int n, k;
    size_t max = sizeof(((molfile_atom_t *)0)->type) - 1;

    while (!found && fgets(line, sizeof(line), f))
    {
        if (!strncmp(line, "_atom_site.", 11))
        {
            if (!in_header)
            {
                ncol = 0;
                cols[0] = cols[1] = -1;
            }
            in_header = 1;
            in_data = 0;
            if (!strncmp(line + 11, "label_atom_id", 13))
                cols[0] = ncol;
            else if (!strncmp(line + 11, "auth_atom_id", 12))
                cols[1] = ncol;
            ncol++;
        }
        else if (in_header || in_data)
        {
            if (line[0] == '#' || line[0] == '_' || !strncmp(line, "loop_", 5) || !strncmp(line, "data_", 5))
            {
                in_header = in_data = 0;
                continue;
            }
            in_header = 0;
            in_data = 1;
            n = mmcif_split_line(line, tokens, 64);
            if (n != ncol || n > 64)
                continue; /* not a whole row on one line: not checked */
            for (k = 0; k < 2; k++)
            {
                if (cols[k] >= 0 && strlen(tokens[cols[k]]) > max)
                {
                    fprintf(stderr, "! File '%s': atom name '%s' is longer than %d characters, which is not supported.\n", fpath, tokens[cols[k]], (int)max);
                    found = 1;
                    break;
                }
            }
        }
    }
    rewind(f);
    return found;
}

/* Model to read: the requested one (1 by default) or, if no atom has it, the
   first model number of the file. The plugin gives model 0 to every atom of a
   file without _atom_site.pdbx_PDB_model_num. Used by both passes. */
static int mmcif_model_to_read(const molfile_atom_t *at_in, int inatoms, int model_number)
{
    int i;
    int requested = model_number;

    if (!model_number)
        model_number = 1;
    for (i = 0; i < inatoms; i++)
        if (at_in[i].modelnumber == model_number)
            return model_number;
    if (inatoms < 1)
        return model_number;
    if (requested)
    {
        static int warned = 0;
        if (!warned)
            fprintf(stderr, "! Warning: model %d not found, reading model %d instead.\n", requested, at_in[0].modelnumber);
        warned = 1;
    }
    return at_in[0].modelnumber;
}

/* Set the element symbol of an atom, and the mass and van der Waals radius
   from fpocket's periodic table, as the PDB reader does (the radii of the
   molfile plugin differ, e.g. for Cl). The plugin gives no atomic number for a
   type_symbol it does not know (D, X, ?): the element is then guessed from the
   atom name as for a PDB file without element column, deuterium being
   treated as hydrogen. Returns 1 if the element had to be guessed. */
static int mmcif_set_element(s_atm *atom, molfile_atom_t *at)
{
    int guessed = 0;
    char *symbol = pte_get_element_from_number(at->atomicnumber);

    if (at->atomicnumber > 0 && strcmp(symbol, "-1"))
    {
        strncpy(atom->symbol, symbol, 3);
    }
    else
    {
        char *name = at->type;
        char guess[sizeof(at->type) + 1];

        if (isdigit((unsigned char)name[0]))
            name++;
        if (name[0] == 'D')
            strcpy(guess, "H");
        else
            guess_element(at->type, guess, at->resname);
        strncpy(atom->symbol, guess, 2);
        atom->symbol[2] = '\0';
        guessed = 1;
    }
    free(symbol);

    atom->mass = pte_get_mass(atom->symbol);
    atom->radius = pte_get_vdw_ray(atom->symbol);
    return guessed;
}

s_pdb *open_mmcif(char *fpath, const char *ligan, const int keep_lig, int model_number, s_fparams *par)
{
    /*COPY FROM rpdb_open of rpdb.c*/
    s_pdb *pdb = NULL;

    char buf[M_PDB_BUF_LEN],
        resb[5]; //, chainb[5];

    int nhetatm = 0,
        natoms = 0,
        natm_lig = 0;
    int i;

    int resnbuf = 0;
    int model_flag = 0;      /*by default we consider that no particular model is read*/
    int model_read = 0;      /*flag tracking the status if a current line is read or not*/
    int cur_model_count = 0; /*when reading NMR models, then count on which model you currently are*/
    s_altloc_filter altloc_filter = {0};
    int first_loc = 0;       /*is the current atom the first alternate location of this atom*/
    pdb = (s_pdb *)my_malloc(sizeof(s_pdb));
    ;
    pdb->n_xlig_atoms = 0;
    pdb->xlig_x = NULL;
    pdb->xlig_y = NULL;
    pdb->xlig_z = NULL;

    pdb->fpdb = fopen_pdb_check_case(fpath, "r"); /*just so free pdb doesnt crash*/

    if (!pdb->fpdb)
    {
        my_free(pdb);
        fprintf(stderr, "! File %s does not exist\n", fpath);
        return NULL;
    }

    if (mmcif_has_too_long_atom_name(pdb->fpdb, fpath))
    {
        fclose(pdb->fpdb);
        my_free(pdb);
        return NULL;
    }

    /***************************************************************/

    molfile_pdbxplugin_init();
    molfile_pdbxplugin_register(NULL, register_cb);
    const char *filetype = "cif";
    int inatoms = 0; /*number of atoms in the  file determined by molfile api*/
    // printf("%s | %s |%d", fpath, filetype, inatoms);
    // printf("\n");
    void *h_in;
    molfile_timestep_t ts_in;
    molfile_atom_t *at_in;
    int optflags[] = {0x0001,0x0040};
    int rc;
    int rc2;
    int j;
    int k;
    h_in = api->open_file_read(fpath, filetype, &inatoms);
    if(!h_in || inatoms<=0){
        fprintf(stderr, "! Structure reading failed or file is empty!\n");
        exit( EXIT_FAILURE );
    }
    at_in = (molfile_atom_t *)calloc(inatoms, sizeof(molfile_atom_t));
    ts_in.coords = (float *)malloc(3 * inatoms * sizeof(float)); /*allocating space for the coords*/
    rc2 = api->read_structure(h_in, optflags, at_in);
    rc = api->read_next_timestep(h_in, inatoms, &ts_in);
    model_number = mmcif_model_to_read(at_in, inatoms, model_number);
    model_flag = 1;
    for (i = 0; i < inatoms; i++) /*loop to go through all atoms*/
    {
        if (at_in[i].altloc[0] == '.' || at_in[i].altloc[0] == '\0')
            at_in[i].altloc[0] = ' ';
        first_loc = mmcif_first_altloc(&altloc_filter, &at_in[i]);
        if (at_in[i].modelnumber == model_number && !strncmp(at_in[i].atom_type, "ATOM", 4) && !is_ligand(par->chain_as_ligand, at_in[i].chain_auth,par->n_chains_as_ligand))
        {
            if (first_loc)
            {
                if (chains_to_delete(par->chain_delete, at_in[i].chain_auth, par->chain_is_kept,par->n_chains_to_delete))
                {
                    /* Atom entry: check if there is a ligand in there (just in case)... */
                    if (ligan && strlen(ligan) > 1 && ligan[0] == at_in[i].resname[0] && ligan[1] == at_in[i].resname[1] && ligan[2] == at_in[i].resname[2])
                    {
                        if (keep_lig)
                        {
                            natm_lig++;
                            natoms++;
                        }
                        /*check this function*/
                    }
                    else if (ligan && strlen(ligan) == 1 && at_in[i].chain_auth[0] == ligan[0])
                    { /*here we have a protein chain defined as ligand...a bit more complex then*/
                        if (keep_lig)
                        {
                            natm_lig++;
                            natoms++;
                        }
                    }
                    else
                    {
                        natoms++;
                    }
                }
                if (par->xlig_resnumber > -1)
                {
                    if (is_ligand(par->chain_as_ligand, at_in[i].chain_auth,par->n_chains_as_ligand))
                    {
                        pdb->n_xlig_atoms++;
                    }
                }
            }
            if (par->xlig_resnumber > -1)
            {

                // if (((is_ligand(par->chain_as_ligand, at_in[i].chain_auth,par->n_chains_as_ligand)) || (par->xlig_chain_code !=NULL && at_in[i].chain_auth[0] == par->xlig_chain_code[0] && at_in[i].resid_auth == par->xlig_resnumber && par->xlig_resname[0] == at_in[i].resname[0] && par->xlig_resname[1] == at_in[i].resname[1] && par->xlig_resname[2] == at_in[i].resname[2]) || (par->xlig_chain_code!=NULL && at_in[i].chain_auth[0] == par->xlig_chain_code[0] && at_in[i].resid_auth == par->xlig_resnumber && par->xlig_resname[0] == at_in[i].resname[0] && par->xlig_resname[1] == at_in[i].resname[1] && par->xlig_resname[2] == at_in[i].resname[2])))
                if (((is_ligand(par->chain_as_ligand, at_in[i].chain_auth,par->n_chains_as_ligand)) || (par->xlig_chain_code !=NULL && strcmp(at_in[i].chain_auth,par->xlig_chain_code)==0 && at_in[i].resid_auth == par->xlig_resnumber && par->xlig_resname[0] == at_in[i].resname[0] && par->xlig_resname[1] == at_in[i].resname[1] && par->xlig_resname[2] == at_in[i].resname[2]) || (par->xlig_chain_code!=NULL && at_in[i].chain_auth[0] == par->xlig_chain_code[0] && at_in[i].resid_auth == par->xlig_resnumber && par->xlig_resname[0] == at_in[i].resname[0] && par->xlig_resname[1] == at_in[i].resname[1] && par->xlig_resname[2] == at_in[i].resname[2])))

                {

                    pdb->n_xlig_atoms++;

                }
            }
        }
        else if ((at_in[i].modelnumber == model_number && !strncmp(at_in[i].atom_type, "HETATM", 6)) || (!strncmp(at_in[i].atom_type, "ATOM", 4) && is_ligand(par->chain_as_ligand, at_in[i].chain_auth,par->n_chains_as_ligand)))
        {

            if (first_loc)
            {
                if (chains_to_delete(par->chain_delete, at_in[i].chain_auth, par->chain_is_kept,par->n_chains_to_delete))
                {
                    if (ligan && strlen(ligan) > 1 && keep_lig && ligan[0] == at_in[i].resname[0] && ligan[1] == at_in[i].resname[1] && ligan[2] == at_in[i].resname[2])
                    {
                        natm_lig++;
                        natoms++;
                    }
                    else if (ligan && strlen(ligan) == 1 && ligan[0] == at_in[i].chain_auth[0])
                    {
                        if (keep_lig)
                            natm_lig++;
                        natoms++;
                    }
                    else
                    {
                        /* Keep specific HETATM given in the static list ST_keep_hetatm */
                        if ((keep_lig && !ligan && strncmp(at_in[i].resname, "HOH", 3) && strncmp(at_in[i].resname, "WAT", 3) && strncmp(at_in[i].resname, "TIP", 3)) || (keep_lig && is_ligand(par->chain_as_ligand, at_in[i].chain_auth,par->n_chains_as_ligand)))
                        {

                            natoms++;
                            nhetatm++;
                        }
                        else if (!is_ligand(par->chain_as_ligand, at_in[i].chain_auth,par->n_chains_as_ligand))
                        {
                            for (j = 0; j < ST_nb_keep_hetatm; j++)
                            {
                                if (!strncmp(ST_keep_hetatm[j], at_in[i].resname, 3))
                                {
                                    nhetatm++;
                                    natoms++;
                                    break;
                                }
                            }
                        }
                    }
                }

                if (is_ligand(par->chain_as_ligand, at_in[i].chain_auth,par->n_chains_as_ligand))
                {
                    pdb->n_xlig_atoms++;
                }
            }
            if (par->xlig_resnumber > -1)
            {   
                if ((is_ligand(par->chain_as_ligand, at_in[i].chain_auth,par->n_chains_as_ligand)) || (par->xlig_chain_code !=NULL && !strcmp(at_in[i].chain_auth,par->xlig_chain_code) && (at_in[i].resid_auth == par->xlig_resnumber) && (par->xlig_resname[0] == at_in[i].resname[0]) && (par->xlig_resname[1] == at_in[i].resname[1]) && (par->xlig_resname[2] == at_in[i].resname[2])) || (par->xlig_chain_code!=NULL && !strcmp(at_in[i].chain_auth, par->xlig_chain_code) && at_in[i].resid_auth == par->xlig_resnumber && par->xlig_resname[0] == at_in[i].resname[0] && par->xlig_resname[1] == at_in[i].resname[1] && par->xlig_resname[2] == at_in[i].resname[2]))
                {
                    pdb->n_xlig_atoms++;
                }
            }
        }
    }
    altloc_filter_free(&altloc_filter);

    if (pdb->n_xlig_atoms)
    {
        pdb->xlig_x = (float *)my_malloc(sizeof(float) * pdb->n_xlig_atoms);
        pdb->xlig_y = (float *)my_malloc(sizeof(float) * pdb->n_xlig_atoms);
        pdb->xlig_z = (float *)my_malloc(sizeof(float) * pdb->n_xlig_atoms);
    }

    if (natoms == 0)
    {
        fprintf(stderr, "! File '%s' contains no atoms...\n", fpath);
        api->close_file_read(h_in);
        free(at_in);
        free(ts_in.coords);
        fclose(pdb->fpdb);
        my_free(pdb);

        return NULL;
    }

    /* Alloc needed memory */
    pdb->latoms = (s_atm *)my_calloc(natoms, sizeof(s_atm));
    pdb->latoms_p = (s_atm **)my_calloc(natoms, sizeof(s_atm *));

    if (nhetatm > 0)
        pdb->lhetatm = (s_atm **)my_calloc(nhetatm, sizeof(s_atm *));
    else
        pdb->lhetatm = NULL;

    if (natm_lig > 0)
        pdb->latm_lig = (s_atm **)my_calloc(natm_lig, sizeof(s_atm *));
    else
        pdb->latm_lig = NULL;

    pdb->natoms = natoms;
    pdb->nhetatm = nhetatm;
    pdb->natm_lig = natm_lig;
    strcpy(pdb->fname, fpath);

    api->close_file_read(h_in);
    free(at_in);
    free(ts_in.coords);
    return pdb;
}

void read_mmcif(s_pdb *pdb, const char *ligan, const int keep_lig, int model_number, s_fparams *params)
{
    int i,
        iatoms,
        ihetatm,
        iatm_lig,
        ligfound;

    char pdb_line[M_PDB_BUF_LEN],
        resb[5];             /* Buffer for the current residue name */
                             // fprintf("%c",resb);
    int model_flag = 0;      /*by default we consider that no particular model is read*/
    int model_read = 0;      /*flag tracking the status if a current line is read or not*/
    int cur_model_count = 0; /*when reading NMR models, then count on which model you currently are*/
    s_altloc_filter altloc_filter = {0};
    int first_loc = 0;       /*is the current atom the first alternate location of this atom*/
    s_atm *atom = NULL;
    s_atm *atoms = pdb->latoms;
    s_atm **atoms_p = pdb->latoms_p;
    s_atm **atm_lig = pdb->latm_lig;
    int guess_flag = 0;
    int nguessed = 0; /* atoms whose element is not known by the plugin */
    static int guess_warned = 0;
    iatoms = 0;
    int i_explicit_ligand_atom = 0; // counter to know on which atom of the ligand we are to define an explicit pocket
    ihetatm = 0;
    iatm_lig = 0;
    ligfound = 0;
    int resnbuf = 0;

    /*******************************************************************************/
    molfile_pdbxplugin_init();
    molfile_pdbxplugin_register(NULL, register_cb);
    const char *filetype = "cif";
    int inatoms = 0; /*number of atoms in the  file determined by molfile api*/

    void *h_in;
    molfile_timestep_t ts_in;
    molfile_atom_t *at_in;
    int optflags = 0x0040;
    int rc;
    int rc2;
    int j;
    int k;

    h_in = api->open_file_read(pdb->fname, filetype, &inatoms);
    if (!h_in || inatoms <= 0)
    {
        fprintf(stderr, "! Structure reading failed or file is empty!\n");
        exit(EXIT_FAILURE);
    }
    at_in = (molfile_atom_t *)calloc(inatoms, sizeof(molfile_atom_t));
    ts_in.coords = (float *)malloc(3 * inatoms * sizeof(float)); /*allocating space for the coords*/
    rc2 = api->read_structure(h_in, &optflags, at_in);
    rc = api->read_next_timestep(h_in, inatoms, &ts_in);

    // printf("READ : %s | %s |%d\n", pdb->fname, filetype, inatoms);
    /* Loop over the pdb file */
    model_flag = 1;
    model_number = mmcif_model_to_read(at_in, inatoms, model_number);
    ; /*here we indicate that a particular model should be read only*/
    for (i = 0; i < inatoms; i++)
    {
        /* Deuterium: the plugin has no atomic number for the symbol D */
        if (at_in[i].atomicnumber == 0 && at_in[i].type[0] == 'D')
            at_in[i].atomicnumber = 1;

        if (at_in[i].altloc[0] == '.' || at_in[i].altloc[0] == '\0')
            at_in[i].altloc[0] = ' ';
        first_loc = mmcif_first_altloc(&altloc_filter, &at_in[i]);

        if (at_in[i].modelnumber == model_number && !strncmp(at_in[i].atom_type, "ATOM", 4) && !is_ligand(params->chain_as_ligand, at_in[i].chain_auth,params->n_chains_as_ligand))
        {

            if (first_loc)
            { /*if within first occurence*/
                /* Enter this if when arg in command line is -r */

                /* Enter this if when arg in command line is -a */
                if (is_ligand(params->chain_as_ligand, at_in[i].chain_auth,params->n_chains_as_ligand))
                {
                    *(pdb->xlig_x + i_explicit_ligand_atom) = ts_in.coords[3 * i];
                    *(pdb->xlig_y + i_explicit_ligand_atom) = ts_in.coords[(3 * i) + 1];
                    *(pdb->xlig_z + i_explicit_ligand_atom) = ts_in.coords[(3 * i) + 2];
                    i_explicit_ligand_atom++;
                }
                if (chains_to_delete(params->chain_delete, at_in[i].chain_auth, params->chain_is_kept,params->n_chains_to_delete)) // deleting the chains we want to delete from pdb file
                {
                    /* Check if the desired ligand is in such an entry */
                    if (ligan && strlen(ligan) > 1 && ligan[0] == at_in[i].resname[0] && ligan[1] == at_in[i].resname[1] && ligan[2] == at_in[i].resname[2])
                    {
                        if (keep_lig)
                        {
                            atom = atoms + iatoms;

                            strcpy(atom->type, at_in[i].atom_type);
                            atom->id = i + 1;
                            mmcif_copy_atom_name(atom, at_in[i].type);
                            atom->pdb_aloc = at_in[i].altloc[0];
                            strcpy(atom->res_name, at_in[i].resname);
                            strcpy(atom->chain, at_in[i].chain_auth);
                            strcpy(atom->label_asym_id, at_in[i].chain);
                            atom->res_id = at_in[i].resid_auth;
                            atom->label_seq_id=at_in[i].resid;
                            atom->pdb_insert = at_in[i].insertion[0];
                            atom->x = ts_in.coords[(3 * i)];
                            atom->y = ts_in.coords[(3 * i) + 1];
                            atom->z = ts_in.coords[(3 * i) + 2];
                            atom->occupancy = at_in[i].occupancy;
                            atom->bfactor = at_in[i].bfactor;
                            nguessed += mmcif_set_element(atom, &at_in[i]);

                            atom->charge = at_in[i].charge;
                            atom->electroneg = pte_get_enegativity(atom->symbol);
                            guess_flag += 1;
                            atom->sort_x = -1;

                            atoms_p[iatoms] = atom;
                            iatoms++;

                            atm_lig[iatm_lig] = atom;
                            iatm_lig++;
                            ligfound = 1;
                        }
                    }
                    else if (ligan && strlen(ligan) == 1 && at_in[i].chain_auth[0] == ligan[0])
                    { /*here we have a protein chain defined as ligand...a bit more complex then*/
                        if (keep_lig)
                        {

                            atom = atoms + iatoms;

                            strcpy(atom->type, at_in[i].atom_type);
                            atom->id = i + 1;
                            mmcif_copy_atom_name(atom, at_in[i].type);
                            atom->pdb_aloc = at_in[i].altloc[0];
                            strcpy(atom->res_name, at_in[i].resname);
                            strcpy(atom->chain, at_in[i].chain_auth);
                            strcpy(atom->label_asym_id, at_in[i].chain);
                            atom->res_id = at_in[i].resid_auth;
                            atom->label_seq_id=at_in[i].resid;
                            atom->pdb_insert = at_in[i].insertion[0];
                            atom->x = ts_in.coords[(3 * i)];
                            atom->y = ts_in.coords[(3 * i) + 1];
                            atom->z = ts_in.coords[(3 * i) + 2];
                            atom->occupancy = at_in[i].occupancy;
                            atom->bfactor = at_in[i].bfactor;
                            nguessed += mmcif_set_element(atom, &at_in[i]);

                            atom->charge = at_in[i].charge;

                            atom->electroneg = pte_get_enegativity(atom->symbol);
                            guess_flag += 1;

                            /* Store additional information not given in the pdb
                            atom->mass = pte_get_mass(atom->symbol);
                            atom->radius = pte_get_vdw_ray(atom->symbol);
                            atom->electroneg = pte_get_enegativity(atom->symbol);*/

                            atom->sort_x = -1;

                            atoms_p[iatoms] = atom;
                            iatoms++;

                            atm_lig[iatm_lig] = atom;
                            iatm_lig++;
                            ligfound = 1;
                        }
                    }

                    else
                    {

                        /* A simple atom not supposed to be stored as a ligand */

                        atom = atoms + iatoms;
                        strcpy(atom->type, at_in[i].atom_type);
                        atom->id = i + 1;
                        mmcif_copy_atom_name(atom, at_in[i].type);
                        atom->pdb_aloc = at_in[i].altloc[0];
                        strcpy(atom->res_name, at_in[i].resname);

                        strcpy(atom->chain, at_in[i].chain_auth);
                        strcpy(atom->label_asym_id, at_in[i].chain);
                        
                        atom->res_id = at_in[i].resid_auth;
                        atom->label_seq_id=at_in[i].resid;
                        atom->pdb_insert = at_in[i].insertion[0];

                        atom->x = ts_in.coords[(3 * i)];
                        atom->y = ts_in.coords[(3 * i) + 1];
                        atom->z = ts_in.coords[(3 * i) + 2];
                        atom->occupancy = at_in[i].occupancy;
                        atom->bfactor = at_in[i].bfactor;
                        nguessed += mmcif_set_element(atom, &at_in[i]);

                        atom->charge = at_in[i].charge;

                        atom->electroneg = pte_get_enegativity(atom->symbol);
                        guess_flag += 1;

                        /* Store additional information not given in the pdb */

                        atom->sort_x = -1;
                        // printf("type : %s, id : %d, name : %s, aloc : %c, res_name : %s, chain  : %s, res_id : %d, pdb_insert : %c, occupancy : %f, b_factor : %f, symbol : %s, charge : %d\n",
                        //        atom->type, atom->id, atom->name, atom->pdb_aloc, atom->res_name, atom->chain, atom->res_id, atom->pdb_insert, atom->occupancy, atom->bfactor, atom->symbol, atom->charge);
                        // printf("electroneg : %s\n",atom->symbol);

                        atoms_p[iatoms] = atom;
                        iatoms++;
                    }
                }
            }
            if (pdb->n_xlig_atoms)
            {
                unsigned short is_chain_ligand=(is_ligand(params->chain_as_ligand, at_in[i].chain_auth,params->n_chains_as_ligand) &&  strncmp(at_in[i].resname, "HOH", 3) && strncmp(at_in[i].resname, "WAT", 3) && strncmp(at_in[i].resname, "TIP", 3));

                if (is_chain_ligand || (params->xlig_chain_code !=NULL && at_in[i].chain_auth[0] == params->xlig_chain_code[0] && at_in[i].resid_auth == params->xlig_resnumber && params->xlig_resname[0] == at_in[i].resname[0] && params->xlig_resname[1] == at_in[i].resname[1] && params->xlig_resname[2] == at_in[i].resname[2]))
                {
                    *(pdb->xlig_x + i_explicit_ligand_atom) = ts_in.coords[3 * i];
                    *(pdb->xlig_y + i_explicit_ligand_atom) = ts_in.coords[(3 * i) + 1];
                    *(pdb->xlig_z + i_explicit_ligand_atom) = ts_in.coords[(3 * i) + 2];
                    i_explicit_ligand_atom++;
                }
            }
        }
        else if ((at_in[i].modelnumber == model_number && !strncmp(at_in[i].atom_type, "HETATM", 6)) || (!strncmp(at_in[i].atom_type, "ATOM", 4) && is_ligand(params->chain_as_ligand, at_in[i].chain_auth,params->n_chains_as_ligand)))
        {

            if (first_loc)
            { /*first occurence*/

                if (is_ligand(params->chain_as_ligand, at_in[i].chain_auth,params->n_chains_as_ligand))
                {
                    *(pdb->xlig_x + i_explicit_ligand_atom) = ts_in.coords[3 * i];
                    *(pdb->xlig_y + i_explicit_ligand_atom) = ts_in.coords[(3 * i) + 1];
                    *(pdb->xlig_z + i_explicit_ligand_atom) = ts_in.coords[(3 * i) + 2];

                    i_explicit_ligand_atom++;
                }
                // fflush(stdout);
                if (chains_to_delete(params->chain_delete, at_in[i].chain_auth, params->chain_is_kept,params->n_chains_to_delete)) // deleting the chains we want to delete from pdb file
                {
                    /* Check if the desired ligand is in HETATM entry */
                    if (ligan && strlen(ligan) > 1 && keep_lig && ligan[0] == at_in[i].resname[0] && ligan[1] == at_in[i].resname[1] && ligan[2] == at_in[i].resname[2])
                    {
                        atom = atoms + iatoms;
                        strcpy(atom->type, at_in[i].atom_type);

                        atom->id = i + 1;
                        mmcif_copy_atom_name(atom, at_in[i].type);
                        atom->pdb_aloc = at_in[i].altloc[0];
                        strcpy(atom->res_name, at_in[i].resname);
                        strcpy(atom->chain, at_in[i].chain_auth);
                        strcpy(atom->label_asym_id, at_in[i].chain);
                        atom->res_id = at_in[i].resid_auth;
                        atom->label_seq_id=at_in[i].resid;
                        atom->pdb_insert = at_in[i].insertion[0];

                        atom->x = ts_in.coords[(3 * i)];
                        atom->y = ts_in.coords[(3 * i) + 1];
                        atom->z = ts_in.coords[(3 * i) + 2];
                        atom->occupancy = at_in[i].occupancy;
                        atom->bfactor = at_in[i].bfactor;
                        nguessed += mmcif_set_element(atom, &at_in[i]);

                        atom->charge = at_in[i].charge;
                        atom->electroneg = pte_get_enegativity(atom->symbol);
                        guess_flag += 1;
                        atom->sort_x = -1;

                        atoms_p[iatoms] = atom;
                        atm_lig[iatm_lig] = atom;

                        iatm_lig++;
                        iatoms++;
                        ligfound = 1;
                    }
                    else if (ligan && strlen(ligan) == 1 && ligan[0] == at_in[i].chain_auth[0])
                    {

                        if (keep_lig)
                        {

                            atom = atoms + iatoms;
                            strcpy(atom->type, at_in[i].atom_type);

                            atom->id = i + 1;
                            mmcif_copy_atom_name(atom, at_in[i].type);
                            atom->pdb_aloc = at_in[i].altloc[0];
                            strcpy(atom->res_name, at_in[i].resname);
                            strcpy(atom->chain, at_in[i].chain_auth);
                            strcpy(atom->label_asym_id, at_in[i].chain);
                            atom->res_id = at_in[i].resid_auth;
                            atom->label_seq_id=at_in[i].resid;
                            atom->pdb_insert = at_in[i].insertion[0];
                            atom->x = ts_in.coords[(3 * i)];
                            atom->y = ts_in.coords[(3 * i) + 1];
                            atom->z = ts_in.coords[(3 * i) + 2];
                            atom->occupancy = at_in[i].occupancy;
                            atom->bfactor = at_in[i].bfactor;
                            nguessed += mmcif_set_element(atom, &at_in[i]);

                            atom->charge = at_in[i].charge;
                            atom->electroneg = pte_get_enegativity(atom->symbol);
                            guess_flag += 1;
                            atom->sort_x = -1;

                            atoms_p[iatoms] = atom;
                            atm_lig[iatm_lig] = atom;

                            iatm_lig++;
                            iatoms++;
                            ligfound = 1;
                        }
                    }
                    else if (pdb->lhetatm)
                    {

                        /* Keep specific HETATM given in the static list ST_keep_hetatm. */
                        if ((keep_lig && !ligan && strncmp(at_in[i].resname, "HOH", 3) && strncmp(at_in[i].resname, "WAT", 3) && strncmp(at_in[i].resname, "TIP", 3)) || (keep_lig && is_ligand(params->chain_as_ligand, at_in[i].chain_auth,params->n_chains_as_ligand)))
                        {

                            atom = atoms + iatoms;
                            strcpy(atom->type, at_in[i].atom_type);
                            atom->id = i + 1;
                            mmcif_copy_atom_name(atom, at_in[i].type);
                            atom->pdb_aloc = at_in[i].altloc[0];
                            strcpy(atom->res_name, at_in[i].resname);
                            strcpy(atom->chain, at_in[i].chain_auth);
                            strcpy(atom->label_asym_id, at_in[i].chain);
                            atom->res_id = at_in[i].resid_auth;
                            atom->label_seq_id=at_in[i].resid;
                            atom->pdb_insert = at_in[i].insertion[0];

                            atom->x = ts_in.coords[(3 * i)];
                            atom->y = ts_in.coords[(3 * i) + 1];
                            atom->z = ts_in.coords[(3 * i) + 2];
                            atom->occupancy = at_in[i].occupancy;
                            atom->bfactor = at_in[i].bfactor;
                            nguessed += mmcif_set_element(atom, &at_in[i]);

                            atom->charge = at_in[i].charge;
                            atom->electroneg = pte_get_enegativity(atom->symbol);
                            guess_flag += 1;
                            atom->sort_x = -1;

                            atoms_p[iatoms] = atom;
                            pdb->lhetatm[ihetatm] = atom;
                            ihetatm++;
                            iatoms++;
                        }
                        else if (!is_ligand(params->chain_as_ligand, at_in[i].chain_auth,params->n_chains_as_ligand))
                        {

                            for (j = 0; j < ST_nb_keep_hetatm; j++)
                            {
                                if (!strncmp(ST_keep_hetatm[j], at_in[i].resname, 3))
                                {

                                    atom = atoms + iatoms;

                                    strcpy(atom->type, at_in[i].atom_type);

                                    atom->id = i + 1;
                                    mmcif_copy_atom_name(atom, at_in[i].type);
                                    atom->pdb_aloc = at_in[i].altloc[0];
                                    strcpy(atom->res_name, at_in[i].resname);
                                    strcpy(atom->chain, at_in[i].chain_auth);
                                    strcpy(atom->label_asym_id, at_in[i].chain);
                                    atom->res_id = at_in[i].resid_auth;
                                    atom->label_seq_id=at_in[i].resid;
                                    atom->pdb_insert = at_in[i].insertion[0];
                                    atom->x = ts_in.coords[(3 * i)];
                                    atom->y = ts_in.coords[(3 * i) + 1];
                                    atom->z = ts_in.coords[(3 * i) + 2];
                                    atom->occupancy = at_in[i].occupancy;
                                    atom->bfactor = at_in[i].bfactor;
                                    nguessed += mmcif_set_element(atom, &at_in[i]);

                                    atom->charge = at_in[i].charge;
                                    atom->electroneg = pte_get_enegativity(atom->symbol);
                                    guess_flag += 1;
                                    atom->sort_x = -1;

                                    atoms_p[iatoms] = atom;
                                    pdb->lhetatm[ihetatm] = atom;
                                    ihetatm++;
                                    iatoms++;

                                    break;
                                }
                            }
                        }
                    }
                }
            }
                                                         
            if (pdb->n_xlig_atoms)
            {

                unsigned short is_chain_ligand=(is_ligand(params->chain_as_ligand, at_in[i].chain_auth,params->n_chains_as_ligand) &&  strncmp(at_in[i].resname, "HOH", 3) && strncmp(at_in[i].resname, "WAT", 3) && strncmp(at_in[i].resname, "TIP", 3));

                if (is_chain_ligand || (params->xlig_chain_code !=NULL && strcmp(at_in[i].chain_auth, params->xlig_chain_code)==0 && at_in[i].resid_auth == params->xlig_resnumber && params->xlig_resname[0] == at_in[i].resname[0] && params->xlig_resname[1] == at_in[i].resname[1] && params->xlig_resname[2] == at_in[i].resname[2]) || (params->xlig_chain_code!=NULL && strcmp(at_in[i].chain_auth, params->xlig_chain_code)==0 && at_in[i].resid_auth == params->xlig_resnumber && params->xlig_resname[0] == at_in[i].resname[0] && params->xlig_resname[1] == at_in[i].resname[1] && params->xlig_resname[2] == at_in[i].resname[2]))
                {                      
                    *(pdb->xlig_x + i_explicit_ligand_atom) = ts_in.coords[3 * i];
                    *(pdb->xlig_y + i_explicit_ligand_atom) = ts_in.coords[(3 * i) + 1];
                    *(pdb->xlig_z + i_explicit_ligand_atom) = ts_in.coords[(3 * i) + 2];
                    i_explicit_ligand_atom++;
                }
            }
        }
        else if (strncmp(at_in[i].atom_type, "CRYST1", 6) == 0)
        {
            rpdb_extract_cryst1(pdb_line, &(pdb->alpha), &(pdb->beta), &(pdb->gamma),
                                &(pdb->A), &(pdb->B), &(pdb->C));
        }
        else if (!strncmp(at_in[i].atom_type, "END ", 3))
            break;
    }
    altloc_filter_free(&altloc_filter);

    if (nguessed > 0 && !guess_warned)
    {
        fprintf(stderr, "! Warning: %d atom(s) without a known element symbol (_atom_site.type_symbol): element guessed from the atom name.\n", nguessed);
        guess_warned = 1;
    }

    pdb->avg_bfactor = 0.0;
    pdb->min_bfactor = 0.0;
    pdb->max_bfactor = 0.0;
    int n_bfactor = 0;
    
    for (i = 0; i < iatoms; i++)
    {
        atom = atoms + i;
        atom->a0 = 0.0;
        atom->dA = 0.0;
        atom->abpa_sourrounding_prob = 0.0;
        atom->abpa = 0;
        atom->ff_charge = 0.0;
        atom->ff_mass = 0.0;
        atom->ff_radius = 0.0;
        atom->ff_well_depth = 0.0;
        atom->ff_well_depth_set = 0;
        /* Statistics over the heavy atoms, the ones the B-factor filter of
           alpha spheres works on */
        if (strcmp(atom->symbol, "H") != 0)
        {
            pdb->avg_bfactor += atom->bfactor;
            if (n_bfactor == 0 || atom->bfactor < pdb->min_bfactor)
                pdb->min_bfactor = atom->bfactor;
            if (n_bfactor == 0 || atom->bfactor > pdb->max_bfactor)
                pdb->max_bfactor = atom->bfactor;
            n_bfactor++;
        }
    }
    int num_h_atoms = get_number_of_h_atoms(pdb);
    pdb->natoms_h = num_h_atoms;
    if (n_bfactor > 0)
        pdb->avg_bfactor /= n_bfactor;
    //        pdb->avg_bfactor=0.0;

    /*if(guess_flag>0) {
        fprintf(stderr, ">! Warning: You did not provide a standard PDB file.\nElements were guessed by fpocket, because not provided in the PDB file. \nThere is no guarantee on the results!\n");
    }*/

    if (ligan && keep_lig && (ligfound == 0 || pdb->natm_lig <= 0))
    {
        fprintf(stderr, ">!  Warning: ligand '%s' not found in the pdb...\n", ligan);
        if (pdb->latm_lig)
            fprintf(stderr, "! Ligand list is not NULL however...\n");
        if (ligfound == 1)
            fprintf(stderr, "! And ligfound == 1!! :-/\n");
    }
    else if (ligfound == 1 && iatm_lig <= 0)
    {
        fprintf(stderr, ">! Warning: ligand '%s' has been detected but no atoms \
						has been stored!\n",
                ligan);
    }
    else if ((ligfound == 1 && pdb->natm_lig <= 0) || (pdb->natm_lig <= 0 && iatm_lig > 0))
    {
        fprintf(stderr, ">! Warning: ligand '%s' has been detected in rpdb_read \
						but not in rpdb_open!\n",
                ligan);
    }
    // write_files(at_in,ts_in,inatoms,0,filetype);
    api->close_file_read(h_in);
    free(at_in);
    free(ts_in.coords);
}

void print_molfile_atom_t(molfile_atom_t *at_in, molfile_timestep_t ts_in, int inatoms)
{

    int j;
    for (j = 0; j < inatoms; j++)
    {
        printf("%d## ", j);
        printf("%f|%f|%f\n", ts_in.coords[3 * j], ts_in.coords[3 * j + 1], ts_in.coords[3 * j + 2]);
        printf("atom TYPE :%s\t", at_in[j].atom_type);
        printf("name : %s\t", at_in[j].name);
        printf("type : %s\t", at_in[j].type);
        printf("resname : %s\t", at_in[j].resname);
        printf("resid : %d\t", at_in[j].resid);
        // printf("segid : %s\t", at_in[j].segid);
        printf("chain : %s\t", at_in[j].chain);
        printf("atomic nb : %d\t", at_in[j].atomicnumber);
        printf("altloc: %s\t", at_in[j].altloc);
        // printf("insertion : %s\t", at_in[j].insertion);
        printf("bfactor : %f\n", at_in[j].bfactor);
        // printf("mass : %f\t", at_in[j].mass);
        // printf("charge : %f\t", at_in[j].charge);
        // printf("radius : %f\t", at_in[j].radius);
        // printf("occupancy : %f\n", at_in[j].occupancy);
    }
}

void write_files(molfile_atom_t *at_in, molfile_timestep_t ts_in, int inatoms, int optflags, char *filetype)
{
    void *h_out;
    const char *filepath = "./data/sample/2P0R_wrote.cif";
    h_out = api->open_file_write(filepath, filetype, inatoms);
    api->write_structure(h_out, optflags, at_in);
    api->write_timestep(h_out, &ts_in);
    api->close_file_write(h_out);
}