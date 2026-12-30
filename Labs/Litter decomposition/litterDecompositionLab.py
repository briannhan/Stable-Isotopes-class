# -*- coding: utf-8 -*-
"""
Created on Wed Dec  2 16:37:50 2026

@author: brian

This script performs some calculations for lab 5, which is a litter
decomposition incubation lab that looks at how changes in temperature and
moisture influences litter decomposition
"""
import os
from pathlib import Path
import pandas as pd
import openpyxl

cwd = Path(os.getcwd())
dataPath = cwd/"Lab 5 Data to Students.xlsx"
data = (pd.read_excel(dataPath)
        .rename(columns={'13C of CO2 (‰)': "d13C"})
        )
# %%
"""Question 2. Question 2 asks to calculate Q10 values for the 10% and 50%
field moisture treatments. The equation for Q10 is

Q10 = (Rate at 30C / Rate at 5C) ^ (10/(T2 - T1))

To do so for each field moisture treatment, I need to calculate the mean rate
at 30C, the mean rate at 5C, and then use these 2 mean rates to get a single
Q10 value for the treatment.

"""
data["fieldMoisture"] = data["Treatment Code"].str.extract(r"([0-9]{1,2}%)")

# Calculating mean respiration rates
meanRespirationRates = (data.groupby("Treatment Code")[["Respiration rate", "d13C"]].mean()
                        .reset_index()
                        .rename(columns={"Respiration rate": "Mean respiration rate",
                                         "d13C": "Mean d13C"})
                        )
d13Cstd = (data.groupby("Treatment Code")["d13C"].std()
           .reset_index()
           .rename(columns={"d13C": "Standard deviation d13C"})
           )
meanRespirationRates = meanRespirationRates.merge(d13Cstd, "inner", "Treatment Code")


meanRespirationRates = (meanRespirationRates.merge(data, "inner", "Treatment Code")
                        .filter(["Treatment Code", "Water Added (ml)", "Temperature (C)", "fieldMoisture", "Mean respiration rate", "Mean d13C", "Standard deviation d13C"])
                        .drop_duplicates()
                        .reset_index(drop=True)
                        )

# Calculating Q10 from mean respiration rates


def Q10(df):
    """
    To be used as the argument in a DataFrame.groupby() in which the argument
    is the dataframe grouped by the field moisture treatment. For each moisture
    treatment, create a column for mean respiration rate at 30C, another column
    for mean respiration at 5C, and then calculate Q10 based on these 2
    columns.

    Parameters
    ----------
    df : Grouped Pandas dataframe
        Pandas dataframe grouped by field moisture treatment.

    Returns
    -------
    The same dataframe with a new column for Q10
    """
    respiration30 = df.loc[df["Temperature (C)"] == 30, "Mean respiration rate"].tolist()[0]
    respiration5 = df.loc[df["Temperature (C)"] == 5, "Mean respiration rate"].tolist()[0]
    df["Respiration at 30C"] = respiration30
    df["Respiration at 5C"] = respiration5
    temperatureChange = 30 - 5
    df["Q10"] = (respiration30/respiration5) ** (10/(temperatureChange))
    return df


Q10calculations = (meanRespirationRates.groupby("fieldMoisture").apply(Q10)
                   .reset_index()
                   .filter(["fieldMoisture", "Respiration at 30C", "Respiration at 5C", "Q10"])
                   .drop_duplicates()
                   )
# %%
# Exporting the calculations
exportPath = cwd/"Means and Q10 calculations.xlsx"
if os.path.exists(exportPath) is False:
    wb = openpyxl.Workbook()
    meansTab = wb.active
    meansTab.title = "Means"
    meansTab.append(meanRespirationRates.columns.tolist())
    meansList = meanRespirationRates.to_numpy().tolist()
    for line in meansList:
        meansTab.append(line)

    Q10tab = wb.create_sheet("Q10 calculations")
    Q10tab.append(Q10calculations.columns.tolist())
    Q10list = Q10calculations.to_numpy().tolist()
    for line in Q10list:
        Q10tab.append(line)
    wb.save(exportPath)
