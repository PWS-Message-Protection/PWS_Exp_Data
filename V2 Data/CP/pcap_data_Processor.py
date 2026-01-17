import pandas as pd
import os
import sys
import re


# Given a regular expression, list the files that match it, and ask for user input
def selectFile(regex, subdirs = False):
	files = []
	if subdirs:
		for (dirpath, dirnames, filenames) in os.walk('.'):
			for file in filenames:
				path = os.path.join(dirpath, file)
				if path[:2] == '.\\': path = path[2:]
				if bool(re.match(regex, path)):
					files.append(path)
	else:
		for file in os.listdir(os.curdir):
			if os.path.isfile(file) and bool(re.match(regex, file)):
				files.append(file)
	
	print()
	if len(files) == 0:
		print(f'No files were found that match "{regex}"')
		print()
		return ''

	print('List of files:')
	for i, file in enumerate(files):
		print(f'  File {i + 1}  -  {file}')
	print()

	selection = None
	while selection is None:
		try:
			i = int(input(f'Please select a file (1 to {len(files)}): '))
		except KeyboardInterrupt:
			sys.exit()
		except:
			pass
		if i > 0 and i <= len(files):
			selection = files[i - 1]
	print()
	return selection

# List the files with a regular expression
def listFiles(regex, directory = ''):
	path = os.path.join(os.curdir, directory)
	return [os.path.join(path, file) for file in os.listdir(path) if os.path.isfile(os.path.join(path, file)) and bool(re.match(regex, file))]


datafile = selectFile('.*_processed.csv', True)
outputFilePath = datafile[:-4] + '_handshakes.csv'

dfFile = pd.read_csv(datafile)
#print(dfFile.head())
dfFile = dfFile.drop(columns=['Unnamed: 8'])
#print(dfFile.head())
dfFile = dfFile.dropna()
#print(dfFile.head())
file_list = dfFile['File path'].unique().tolist()
dfcolumn = ['sampleNo','MIB','SIB1','SIB2_SIB10','SIB3_SIB12','RAR' ,'RRC_Req','RRC_Setup','RRC_Complete','RRC_Release']
dfoutput = pd.DataFrame(columns=dfcolumn)


for file in file_list:
	#print(file)
	mac_1 = dfFile.loc[dfFile['File path']== file]
	sampleNo = mac_1['Sample number'].iloc[0]
	try:
		def get_timestamp(df, keyword):
			"""Helper function to get the first timestamp of a given keyword safely."""
			filtered = df[df['Packet Information Summary'].str.contains(keyword, na=False)]
			return filtered['Timestamp (s)'].iloc[0] if not filtered.empty else None

		# Extract timestamps safely
		mib = get_timestamp(mac_1, 'MasterInformationBlock')
		sib1 = get_timestamp(mac_1, 'SystemInformationBlockType1')
		sib2_sib10 = get_timestamp(mac_1, 'SIB2 SIB10')
		sib3_sib12 = get_timestamp(mac_1, 'SIB3 SIB12')
		rar = get_timestamp(mac_1, 'RAR')
		rrc_req = get_timestamp(mac_1, 'RRCConnectionRequest')
		rrc_setup = get_timestamp(mac_1, 'RRCConnectionSetup')
		rrc_complete = get_timestamp(mac_1, 'RRCConnectionSetupComplete')
		rrc_release = get_timestamp(mac_1, 'RRCConnectionRelease')

		# Append extracted values to dfoutput
		dfoutput = dfoutput._append({
			dfcolumn[0]: sampleNo,
			dfcolumn[1]: mib,
			dfcolumn[2]: sib1,
			dfcolumn[3]: sib2_sib10,
			dfcolumn[4]: sib3_sib12,
			dfcolumn[5]: rar,
			dfcolumn[6]: rrc_req,
			dfcolumn[7]: rrc_setup,
			dfcolumn[8]: rrc_complete,
			dfcolumn[9]: rrc_release
		}, ignore_index=True)

	except Exception as e:
		print(f"Error in pcap file: {e}")

	
dfoutput['sampleNo'] = dfoutput['sampleNo'].astype(pd.Int64Dtype())
# print(dfoutput)
dfoutput.to_csv(outputFilePath,index=False)


dfcol = ['sampleNo','SIB10_SIB1','SIB12_SIB10','RAR_SIB1','RRC_Con']
dfOutputProcessed = pd.DataFrame(columns=dfcol)

dfOutputProcessed['sampleNo'] =  dfoutput['sampleNo']
dfOutputProcessed['SIB10_SIB1'] = dfoutput['SIB2_SIB10'] - dfoutput['SIB1']
dfOutputProcessed['SIB12_SIB10'] = dfoutput['SIB3_SIB12'] - dfoutput['SIB2_SIB10']
dfOutputProcessed['RAR_SIB1'] = dfoutput['RAR'] - dfoutput['SIB1']
dfOutputProcessed['RRC_Con'] = dfoutput['RRC_Complete'] - dfoutput['SIB1']

outputFilePath = datafile[:-4] + '_net_time_duration.csv'
dfOutputProcessed = dfOutputProcessed.dropna()
dfOutputProcessed.to_csv(outputFilePath,index=False)
