#This program processed the srsRAN Log files 


import re
import csv
import os
import glob


# Define the directory to search
search_directory = '.'

# List all directories starting with "Sample"
sample_directories = [d for d in os.listdir(search_directory) if os.path.isdir(os.path.join(search_directory, d)) and d.endswith('PCAP_logs')]

print(sample_directories)


for directory in sample_directories:
    # Define the log file path and the output CSV file path
    #print(directory)
    all_files = glob.glob(directory + "/ue*.log")    # Type of the files. All files begins with epc
    #print(all_files)

    
    for file in all_files:
        #log_file_path = os.path.join(directory, 'epc1m901.log')
        log_file_path = file
        f = os.path.splitext(os.path.basename(file))[0]
        csv_file_path = os.path.join(directory, f+'.csv')
        #print(csv_file_path)
    
        
    
        # Regular expression patterns to extract data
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
        with open(log_file_path, 'r') as log_file, open(csv_file_path, 'w', newline='') as csv_file:
            csv_writer = csv.writer(csv_file)
            # Write the CSV header
            csv_writer.writerow(['Time', 'Component', 'Level', 'Message'])
            
            for line in log_file:
                # Process only lines that start with the date "2024-06-27"
                if not line.startswith('2025'):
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

        print(f"Log data has been successfully written to {csv_file_path}")

