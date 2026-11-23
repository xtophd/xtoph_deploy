#!/usr/bin/python3
#
# redfish-dell-virtualmedia-eject.py
#
#   The curl equivalent:
#
#      curl --insecure                          \
#           -s                                  \
#           -u <username>:<password>            \
#           -X POST                             \
#           -H "Content-Type: application/json" \
#           -d '{}'                             \
#           https://<bmc-ip>/redfish/v1/Managers/iDRAC.Embedded.1/VirtualMedia/CD/Actions/VirtualMedia.EjectMedia 
#

import argparse
import json
import requests
import sys
import warnings



##
##    Disable warning messages
##

warnings.filterwarnings("ignore")



##
##    Load commandline arguments
##

parser = argparse.ArgumentParser(description="redfish utility for dell: eject virtual media")

parser.add_argument('-i', help='drac ip or hostname', required=True)
parser.add_argument('-u', help='username', required=True)
parser.add_argument('-p', help='password', required=True)
parser.add_argument('-m', help='media image url', required=False)

args = vars(parser.parse_args())

bmc_ip       = args["i"]
bmc_username = args["u"]
bmc_password = args["p"]


##
##    Get virtualmedia status
##
##    NOTE: the value we want is a boolean, so simple evaluation works
##

url      = 'https://%s/redfish/v1/Managers/iDRAC.Embedded.1/VirtualMedia/CD' % bmc_ip
response = requests.get(url, auth=(bmc_username, bmc_password), verify=False)

data = response.json()

if ( data['Inserted'] ):
    result = "inserted"
else:
    result = "ejected"

## 
##    Eject Virtual Media
## 

if result != "ejected":

    url      = 'https://%s/redfish/v1/Managers/iDRAC.Embedded.1/VirtualMedia/CD/Actions/VirtualMedia.EjectMedia' % bmc_ip
    headers  = {'content-type': 'application/json'}
    
    response = requests.post(url, data='{}', headers=headers, auth=(bmc_username, bmc_password), verify=False)
    
    result_code = response.status_code
    
    if result_code == 204:
        print("SUCCESS: result code %s returned" % result_code)
    else:
        print("FAIL: result code %s returned" % result_code)
        print(response.json())
        sys.exit(1)

else:
    print("SUCCESS: vMEDIA is already ejected")

