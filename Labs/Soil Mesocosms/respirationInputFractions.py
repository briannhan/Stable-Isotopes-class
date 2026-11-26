# -*- coding: utf-8 -*-
"""
Created on Sat Nov 21 16:45:03 2026

@author: brian

This script is to answer Task 3 question 2 of the lab which is about the
fractions of different inputs to respiration from our mesocosms.
"""
import os
from pathlib import Path
import pandas as pd
import itertools
import openpyxl

cwd = Path(os.getcwd())
dataPath = cwd/"261014 Incubation Lab - Class Generated Data.xlsx"
data = (pd.read_excel(dataPath)
        .query("`Jar#`.notna() & (Type != 'Blank')")
        )

soilIsotopePath = cwd/"GEOL 597 Lab 3-KAEFS data final.xlsx"
soilIsotope = (pd.read_excel(soilIsotopePath, usecols=[0, 1, 2, 3, 4, 5])
               .query("`Sample Code`.notna() & (Depth == '5-15')")
               .rename(columns={"LC": "Type", "Plot": "plotNumber"})
               )

oldColumns = data.columns.tolist()
d13Crename = {"1st accumulation 13C of CO2 (‰)": "1st accumulation d13C",
              "2nd accumulation 13C of CO2 (‰)": "2nd accumulation d13C",
              "3rd accumulation 13C of CO2 (‰)": "3rd accumulation d13C"}
if len(set(d13Crename.keys()) & set(data.columns.tolist())) > 0:
    data = data.rename(columns=d13Crename)
soilIsotope.loc[soilIsotope.Type == "Transitional Grassland", "Type"] = "Grass"
soilIsotope.loc[soilIsotope.Type == "ERC Tree", "Type"] = "Tree"
soilIsotope.loc[soilIsotope.Type == "ERC Grove", "Type"] = "Grove"
soilIsotope["plot"] = soilIsotope["Sample Code"].str.extract(r"(?P<plot>[A-Z]+[0-9]{1,2})")
soilIsotope.loc[soilIsotope.Type == "Grove", "plot"] = "ERCG" + soilIsotope.plotNumber.astype("string").str[0]
data.loc[data.Type != "Blank", "plot"] = data.ID.str.extract(r"(?P<plot>[A-Z]+[0-9]{1,2})")
combined = data.merge(soilIsotope, "outer", ["Type", "plot"])
# %%
"""Starting to answer Task 3 question 2 now. I'm starting with part a"""
combined.loc[combined.Type.isin(["Tree", "Grove"]), "C3endmember"] = -27.4
combined.loc[combined.Type == "Grass", "C3endmember"] = -28.5
combined["C4endmember"] = -13.7
combined["1st accumulation, F_C4"] = (combined["1st accumulation d13C"] - combined.C3endmember)/(combined.C4endmember - combined.C3endmember)
combined["2nd accumulation, F_C4"] = (combined["2nd accumulation d13C"] - combined.C3endmember)/(combined.C4endmember - combined.C3endmember)
combined["3rd accumulation, F_C4"] = (combined["3rd accumulation d13C"] - combined.C3endmember)/(combined.C4endmember - combined.C3endmember)
# %%
"""Part b. This is only asking for F_TGL for the ERC trees and groves. I don't
have to perform the same calculations on each grass plot."""
combined["grassLitterEndmember"] = -15.3
# combined.loc[combined.Type != "Grass", "1st accumulation, F_TGL"] = (combined["1st accumulation d13C"] - combined.C3endmember)/(combined.grassLitterEndmember - combined.C3endmember)
# combined.loc[combined.Type != "Grass", "2nd accumulation, F_TGL"] = (combined["2nd accumulation d13C"] - combined.C3endmember)/(combined.grassLitterEndmember - combined.C3endmember)
# combined.loc[combined.Type != "Grass", "3rd accumulation, F_TGL"] = (combined["3rd accumulation d13C"] - combined.C3endmember)/(combined.grassLitterEndmember - combined.C3endmember)

combined["1st accumulation, F_TGL"] = (combined["1st accumulation d13C"] - combined.C3endmember)/(combined.grassLitterEndmember - combined.C3endmember)
combined["2nd accumulation, F_TGL"] = (combined["2nd accumulation d13C"] - combined.C3endmember)/(combined.grassLitterEndmember - combined.C3endmember)
combined["3rd accumulation, F_TGL"] = (combined["3rd accumulation d13C"] - combined.C3endmember)/(combined.grassLitterEndmember - combined.C3endmember)

# %%
"""I got full points on part C last time so now I'm doing D. This part wants
me to use the mean d13C of grass soils as the grassland endmember. I'm assuming
that each tree or grove will use its own soil as the endmember. Like part B,
this is only for ERC groves and trees."""
meanSoilIsotopeRatios = (combined.groupby("Type")["iTOC"].mean()
                         .reset_index(drop=False)
                         .rename(columns={"iTOC": "meanSoilD13C"})
                         )
if "meanSoilD13C" not in combined.columns.tolist():
    combined = combined.merge(meanSoilIsotopeRatios, "inner", "Type")
combined.loc[combined.Type != "Grass", "1st accumulation, F_PTGS"] = (combined["1st accumulation d13C"] - combined.iTOC)/(meanSoilIsotopeRatios.loc[meanSoilIsotopeRatios.Type == "Grass", "meanSoilD13C"].tolist()[0] - combined.iTOC)
combined.loc[combined.Type != "Grass", "2nd accumulation, F_PTGS"] = (combined["2nd accumulation d13C"] - combined.iTOC)/(meanSoilIsotopeRatios.loc[meanSoilIsotopeRatios.Type == "Grass", "meanSoilD13C"].tolist()[0] - combined.iTOC)
combined.loc[combined.Type != "Grass", "3rd accumulation, F_PTGS"] = (combined["3rd accumulation d13C"] - combined.iTOC)/(meanSoilIsotopeRatios.loc[meanSoilIsotopeRatios.Type == "Grass", "meanSoilD13C"].tolist()[0] - combined.iTOC)
# %%
"""Let's do part C as well since I might need the values from part C for part
E."""
# combined.loc[combined.Type != "Grass", "1st accumulation, F_MTGS"] = (combined["1st accumulation d13C"] - combined.C3endmember)/(meanSoilIsotopeRatios.loc[meanSoilIsotopeRatios.Type == "Grass", "meanSoilD13C"].tolist()[0] - combined.C3endmember)
# combined.loc[combined.Type != "Grass", "2nd accumulation, F_MTGS"] = (combined["2nd accumulation d13C"] - combined.C3endmember)/(meanSoilIsotopeRatios.loc[meanSoilIsotopeRatios.Type == "Grass", "meanSoilD13C"].tolist()[0] - combined.C3endmember)
# combined.loc[combined.Type != "Grass", "3rd accumulation, F_MTGS"] = (combined["3rd accumulation d13C"] - combined.C3endmember)/(meanSoilIsotopeRatios.loc[meanSoilIsotopeRatios.Type == "Grass", "meanSoilD13C"].tolist()[0] - combined.C3endmember)


combined["1st accumulation, F_MTGS"] = (combined["1st accumulation d13C"] - combined.C3endmember)/(meanSoilIsotopeRatios.loc[meanSoilIsotopeRatios.Type == "Grass", "meanSoilD13C"].tolist()[0] - combined.C3endmember)
combined["2nd accumulation, F_MTGS"] = (combined["2nd accumulation d13C"] - combined.C3endmember)/(meanSoilIsotopeRatios.loc[meanSoilIsotopeRatios.Type == "Grass", "meanSoilD13C"].tolist()[0] - combined.C3endmember)
combined["3rd accumulation, F_MTGS"] = (combined["3rd accumulation d13C"] - combined.C3endmember)/(meanSoilIsotopeRatios.loc[meanSoilIsotopeRatios.Type == "Grass", "meanSoilD13C"].tolist()[0] - combined.C3endmember)
# %%
"""Now doing part E. The F values that I'll do this subtraction from are F_C4,
F_TGL, F_PTGS, and F_MTGS. I'll create combinations of these and then for each
combination, I'll subtract the F-value for the 1st accumulation period from the
other F-value for the 1st accumulation period, same with the 2nd accumulation
period, etc,. I will make 3 tables, 1 for each accumulation period"""
parameters = ["F_C4", "F_TGL", "F_PTGS", "F_MTGS"]
combos = list(itertools.combinations(parameters, 2))
first = (combined.copy()
         .drop(columns=["2nd accumulation, F_C4", "2nd accumulation, F_TGL",
                        "2nd accumulation, F_PTGS", "2nd accumulation, F_MTGS",
                        "3rd accumulation, F_C4", "3rd accumulation, F_TGL",
                        "3rd accumulation, F_PTGS", "3rd accumulation, F_MTGS"])
         )
second = (combined.copy()
          .drop(columns=["1st accumulation, F_C4", "1st accumulation, F_TGL",
                         "1st accumulation, F_PTGS", "1st accumulation, F_MTGS",
                         "3rd accumulation, F_C4", "3rd accumulation, F_TGL",
                         "3rd accumulation, F_PTGS", "3rd accumulation, F_MTGS"])
          )
third = (combined.copy()
         .drop(columns=["2nd accumulation, F_C4", "2nd accumulation, F_TGL",
                        "2nd accumulation, F_PTGS", "2nd accumulation, F_MTGS",
                        "1st accumulation, F_C4", "1st accumulation, F_TGL",
                        "1st accumulation, F_PTGS", "1st accumulation, F_MTGS"])
         )
for combo in combos:
    differenceColumn = "{0} - {1}".format(combo[0], combo[1])
    first[differenceColumn] = first["1st accumulation, {0}".format(combo[0])] - first["1st accumulation, {0}".format(combo[1])]
    second[differenceColumn] = second["2nd accumulation, {0}".format(combo[0])] - second["2nd accumulation, {0}".format(combo[1])]
    third[differenceColumn] = third["3rd accumulation, {0}".format(combo[0])] - third["3rd accumulation, {0}".format(combo[1])]
# %%
"""Now, doing part F."""
combined["1st accumulation, epsilon"] = combined["1st accumulation d13C"] - combined.iTOC
combined["2nd accumulation, epsilon"] = combined["2nd accumulation d13C"] - combined.iTOC
combined["3rd accumulation, epsilon"] = combined["3rd accumulation d13C"] - combined.iTOC
# %%
"""Let's sort the dataframes so that they're the same original order as how Tim
had them."""
orderPath = cwd/"Incubation jars order.xlsx"
orderDF = pd.read_excel(orderPath)
orderMerge1 = orderDF.columns.tolist()
orderMerge1.remove("Order")
orderMerge1.remove("1st accumulation 13C of CO2 (‰)")
orderMerge1.remove("2nd accumulation 13C of CO2 (‰)")
orderMerge1.remove("3rd accumulation 13C of CO2 (‰)")
combined2 = (combined.merge(orderDF, "outer", orderMerge1)
             .sort_values("Order")
             )

first2 = (first.merge(orderDF, "outer", orderMerge1)
          .sort_values("Order")
          )

second2 = (second.merge(orderDF, "outer", orderMerge1)
           .sort_values("Order")
           )

third2 = (third.merge(orderDF, "outer", orderMerge1)
          .sort_values("Order")
          )

# %%
"""Exporting an Excel file with a ReadMe tab and 4 other dataframes
- combined2
- first2
- second2
- third2
"""
n = [["This Excel file is to answer Task 3 question 2, which have 6 parts"],
     ["(a, b, c, d, e, f). While I was given full credit for part c, I still"],
     ["redid my calculations for this part anyway so that I can do part e."],
     [""],
     ["Parts a-d calculated F_C4, F_TGL, F_MTGS, and F_PTGS. Part e then asked"],
     ["to subtract each of these F-values from each other. This results in 6"],
     ["combinations of F values (1) F_C4 - F_TGL or vice versa, (2) F_C4 - F_PTGS,"],
     ["(3) F_C4 - F_MTGS, (4) F_TGL - F_PTGS, (5) F_TGL - F_MTGS, and (6) F_PTGS - F_MTGS."],
     ["Because there are 3 accumulation periods, I would need to do each of"],
     ["these 6 subtractions for each accumulation period. As a result, I made"],
     ["3 tabs to answer part e, with each tab for a specific accumulation period."],
     ["The tabs are 'Part e, 1st period', 'Part e, 2nd period', and 'Part e, 3rd period'."],
     ["Each subtraction is performed in a labeled column in each tab, such that"],
     ["each tab has 6 columns to perform all 6 subtractions."],
     [""],
     ["Part f then asked for the epsilon. The tab 'Parts a-d, f' contains the"],
     ["calculated F values from parts a-d as well as the epsilon from part f."]
     ]
task3question2path = cwd/"Task 3, question 2.xlsx"
if os.path.exists(task3question2path) is False:
    wb = openpyxl.Workbook()
    readMeTab = wb.active
    readMeTab.title = "ReadMe"
    for line in n:
        readMeTab.append(line)

    adfTab = wb.create_sheet("Parts a-d, f")
    adfTab.append(combined2.columns.tolist())
    combined2data = combined2.to_numpy().tolist()
    for line in combined2data:
        adfTab.append(line)

    e1tab = wb.create_sheet("Part e, 1st period")
    e1tab.append(first2.columns.tolist())
    first2data = first2.to_numpy().tolist()
    for line in first2data:
        e1tab.append(line)
    
    e2tab = wb.create_sheet("Part e, 2nd period")
    e2tab.append(second2.columns.tolist())
    second2data = second2.to_numpy().tolist()
    for line in second2data:
        e2tab.append(line)
    
    e3tab = wb.create_sheet("Part e, 3rd period")
    e3tab.append(third2.columns.tolist())
    third2data = third2.to_numpy().tolist()
    for line in third2data:
        e3tab.append(line)

    wb.save(task3question2path)
