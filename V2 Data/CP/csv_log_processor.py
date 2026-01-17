#This program is process log file information from the csv files

import re
import csv
import os
import glob
import pandas as pd
from datetime import datetime



def log_processor(file):
    csv_file_path = os.path.join(directory, 'ue_log.csv')
    patterns = {
        'time': re.compile(r'^(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2}:\d{2}\.\d+)'),
        #'component': re.compile(r'\[\s*(\w+)\s*\]'),
        #'level': re.compile(r'\[\s*(\w+)\s*\]'),
        #'message': re.compile(r'\[.*\]\s*(.*)')


        'component': re.compile(r'\[(\w+)\s*\]'),
        'level': re.compile(r'\[\s*([A-Z])\s*\]'),
        'message': re.compile(r'\[.*?\]\s*(.*)')
        }

    # Open the log file and CSV file
    with open(file, 'r') as log_file, open(csv_file_path, 'w', newline='') as csv_file:
        csv_writer = csv.writer(csv_file)
        # Write the CSV header
        csv_writer.writerow(['Time', 'Component', 'Level', 'Message'])
            
        for line in log_file:
            # Process only lines that start with the date "2024-06-27"
            if not line.startswith('2026'):
                continue
                
            time_match = patterns['time'].search(line)
            component_match = patterns['component'].findall(line)
            level_match = patterns['level'].findall(line)
            message_match = patterns['message'].search(line)
                
            # Extract data from the matches
            time = f"{time_match.group(1)} {time_match.group(2)}" if time_match else ''
            component = component_match[0] if component_match else ''
            level = component_match[1] if len(component_match) > 1 else ''
            message = message_match.group(1) if message_match else ''
                
            # Write the extracted data to the CSV file
            csv_writer.writerow([time, component, level, message])
        




# Define the directory to search
search_directory = '.'

# List all directories starting with "Sample"
sample_directories = [d for d in os.listdir(search_directory) if os.path.isdir(os.path.join(search_directory, d)) and d.startswith('TX_PWR')]

print(sample_directories)

for directory in sample_directories:
    outputFilePath = directory + "_log.csv"
    dfcolumn = ['Sample','SIB1_Start','SIB1_RX_Time','SIB1_RX','SIB10_Proc_Start','SIB10_Proc_Stop','SIB11_Proc_Start','SIB11_Proc_Stop','SIB12_Proc_Start','SIB12_Proc_Stop','SIB10_Proc','SIB10_RX','SIB11_Proc','SIB12_Proc','SIB12_RX','SIB1_Proc']
    dfoutput = pd.DataFrame(columns=dfcolumn)
    # Define the log file path and the output CSV file path
    print(directory)
    all_files = glob.glob(directory + "/ue*.log")    # Type of the files. All files begins with epc
    #print(all_files)
    for file in all_files:
        #print(file)
        log_file_path = file
        log_processor(log_file_path)
        f = os.path.splitext(os.path.basename(file))[0]
        df = pd.read_csv(directory+"/ue_log.csv")
        #print(df.head())
        try:
            def get_timestamp(df, keyword):
                """Helper function to get the first timestamp of a given keyword safely."""
                time_format = "%Y-%m-%d %H:%M:%S.%f"
                filtered = df[df['Message'].str.contains(keyword, na=False)]
                return datetime.strptime(filtered['Time'].iloc[0],time_format) if not filtered.empty else None
            
            start = get_timestamp(df, 'Proc "SI Acquire" - Starting SI Acquisition procedure for SIB1')
            sib1 = get_timestamp(df, 'Rx systemInformationBlockType1') 
            sib1_r = get_timestamp(df, 'Proc "Cell Search" - Completed successfully')
            sib10_s1 = get_timestamp(df, 'SIB10 Processing Start')
            sib10_s2 = get_timestamp(df, 'SIB10 Processing End')
            sib11_s1 = get_timestamp(df, 'SIB11 Processing Start')
            sib11_s2 = get_timestamp(df, 'SIB11 Processing End')
            sib12_s1 = get_timestamp(df, 'SIB12 Processing Start')
            sib12_s2 = get_timestamp(df, 'SIB12 Processing End')
            sib1_r_time = (sib1-start).total_seconds() * 1000
            sib1_p = (sib1_r - sib1).total_seconds() * 1000
            sib10_p = (sib10_s2 - sib10_s1).total_seconds() * 1000
            sib11_p = (sib11_s2 - sib11_s1).total_seconds() * 1000
            sib12_p = (sib12_s2 - sib12_s1).total_seconds() * 1000
            sib10_r = (sib10_s2 - sib1).total_seconds() * 1000
            sib12_r = (sib12_s2 - sib10_s2).total_seconds() * 1000
            dfoutput = dfoutput._append({
                dfcolumn[0]: f[2:],
                dfcolumn[1]: start,
                dfcolumn[2]: sib1,
                dfcolumn[3]: sib1_r_time,
                dfcolumn[4]: sib10_s1,
                dfcolumn[5]: sib10_s2,
                dfcolumn[6]: sib11_s1,
                dfcolumn[7]: sib11_s2,
                dfcolumn[8]: sib12_s1,
                dfcolumn[9]: sib12_s2,
                dfcolumn[10]: sib10_p,
                dfcolumn[11]: sib10_r,
                dfcolumn[12]: sib11_p,
                dfcolumn[13]: sib12_p,
                dfcolumn[14]: sib12_r,
                dfcolumn[15]: sib1_p
            }, ignore_index=True)
        except Exception as e:
             print(f"Error in {file} csv file: {e}")

    dfoutput.to_csv(outputFilePath,index=False,date_format="%Y-%m-%d %H:%M:%S.%f")
    

