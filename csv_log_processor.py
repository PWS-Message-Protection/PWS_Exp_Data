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
sample_directories = [d for d in os.listdir(search_directory) if os.path.isdir(os.path.join(search_directory, d)) and d.endswith('PCAP_logs')]

print(sample_directories)







for directory in sample_directories:
    outputFilePath = directory + ".csv"
    dfcolumn = ['SIB1','SIB10_Proc_Start','SIB10_Proc_Stop','SIB12_Proc_Start','SIB12_Proc_Stop','SIB10_Proc','SIB10_RX','SIB12_Proc','SIB12_RX','SIB1_Proc']
    dfoutput = pd.DataFrame(columns=dfcolumn)
    # Define the log file path and the output CSV file path
    print(directory)
    all_files = glob.glob(directory + "/ue*.csv")    # Type of the files. All files begins with epc
    #print(all_files)
    for file in all_files:
        #print(file)
        f = os.path.splitext(os.path.basename(file))[0]
        df = pd.read_csv(file)
        #print(df.head())
        try:
            def get_timestamp(df, keyword):
                """Helper function to get the first timestamp of a given keyword safely."""
                time_format = "%Y-%m-%d %H:%M:%S.%f"
                filtered = df[df['Message'].str.contains(keyword, na=False)]
                return datetime.strptime(filtered['Time'].iloc[0],time_format) if not filtered.empty else None
            
            sib1 = get_timestamp(df, 'Rx systemInformationBlockType1') 
            sib1_r = get_timestamp(df, 'Proc "Cell Search" - Completed successfully')
            sib10_s1 = get_timestamp(df, 'Processing SIB10')
            sib10_s2 = get_timestamp(df, 'SIB10 received')
            sib12_s1 = get_timestamp(df, 'Processing SIB12')
            sib12_s2 = get_timestamp(df, 'SIB12 received')
            sib1_p = (sib1_r - sib1).total_seconds() * 1000
            sib10_p = (sib10_s2 - sib10_s1).total_seconds() * 1000
            sib12_p = (sib12_s2 - sib12_s1).total_seconds() * 1000
            sib10_r = (sib10_s2 - sib1).total_seconds() * 1000
            sib12_r = (sib12_s2 - sib10_s2).total_seconds() * 1000
            dfoutput = dfoutput._append({
                dfcolumn[0]: sib1,
                dfcolumn[1]: sib10_s1,
                dfcolumn[2]: sib10_s2,
                dfcolumn[3]: sib12_s1,
                dfcolumn[4]: sib12_s2,
                dfcolumn[5]: sib10_p,
                dfcolumn[6]: sib10_r,
                dfcolumn[7]: sib12_p,
                dfcolumn[8]: sib12_r,
                dfcolumn[9]: sib1_p
            }, ignore_index=True)
        except Exception as e:
             print(f"Error in csv file: {e}")

    dfoutput.to_csv(outputFilePath,index=False,date_format="%Y-%m-%d %H:%M:%S.%f")
    