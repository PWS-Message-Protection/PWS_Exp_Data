#This program is process log file information from the csv files

import re
import csv
import os
import glob
import pandas as pd
from datetime import datetime


# Define the directory to search
search_directory = '.'

# List all directories starting with "Sample"
sample_directories = [d for d in os.listdir(search_directory) if os.path.isdir(os.path.join(search_directory, d)) and d.startswith('TX_PWR')]

print(sample_directories)





for directory in sample_directories:
    outputFilePath = directory + "_metrics.csv"
    dfcolumn = ['Sample', 'RSRP', 'SNR']
    dfoutput = pd.DataFrame(columns=dfcolumn)
    # Define the log file path and the output CSV file path
    print(directory)
    all_files = glob.glob(directory + "/ue_metrics*.csv")    # Type of the files. All files begins with epc
    #print(all_files)
    for file in all_files:
        print(file)
        f = os.path.splitext(os.path.basename(file))[0]
        
    
        #print(df.head())
        try:
            df = pd.read_csv(file,sep=';')
            rsrp=df[df['rsrp']!=0]['rsrp'].mean()
            snr=df[df['dl_snr']!=0]['dl_snr'].mean()

            dfoutput = dfoutput._append({
                dfcolumn[0]: f[10:],
                dfcolumn[1]: rsrp,
                dfcolumn[2]: snr,
            }, ignore_index=True)
        except Exception as e:
             print(f"Error in {f} csv file: {e}")

    dfoutput.to_csv(outputFilePath,index=False)
    