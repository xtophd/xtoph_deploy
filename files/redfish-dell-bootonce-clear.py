#!/usr/bin/python3
#
# redfish-dell-bootonce-clear.py
#
#   Usage:
#    
#      python3 redfish-dell-bootonce-clear.py -u $BMC_USER -p $BMC_PASS -i $BMC_IP
#
#   The curl equivalent:
#
#      
#          Show the Job Queue
#          curl --insecure -s -u $BMC_USER:$BMC_PASS 'https://$BMC_IP/redfish/v1/Managers/iDRAC.Embedded.1/Jobs' | jq
#
#          Clear the Job Queue
#          curl --insecure -s -u $BMC_USER:$BMC_PASS -H "Content-Type: application/json" -X "POST" -d '{ "JobID": "JID_CLEARALL_FORCE" }' 'https://192.168.10.53/redfish/v1/Managers/iDRAC.Embedded.1/Oem/Dell/DellJobService/Actions/DellJobService.DeleteJobQueue' | jq 
#     
#          Clear BootOnce flag
#          curl  --insecure -s -u $BMC_USER:$BMC_PASS 'https://$BMC_IP/redfish/v1/Systems/System.Embedded.1/' | jq '.Boot'
#

import argparse
import json
import requests
import sys
import warnings
import re

##
##    Disable warning messages
##

warnings.filterwarnings("ignore")

##
##    Load commandline arguments
##

parser = argparse.ArgumentParser(description="redfish utility for dell: report boot-once status")

parser.add_argument('-i', help='drac ip or hostname', required=True)
parser.add_argument('-u', help='username', required=True)
parser.add_argument('-p', help='password', required=True)

args = vars(parser.parse_args())

bmc_ip       = args["i"]
bmc_username = args["u"]
bmc_password = args["p"]

##
##    Determine what mode we're in (UEFI vs Legacy/BIOS)
## 

url      = 'https://%s/redfish/v1/Systems/System.Embedded.1/' % bmc_ip
response = requests.get(url,auth=(bmc_username, bmc_password), verify=False)

data = response.json()

override_mode   = data['Boot']['BootSourceOverrideMode']
override_target = data['Boot']['BootSourceOverrideTarget']

print("Current Override Mode: %s" % override_mode)
print("Current Override Target: %s" % override_target)

if override_target != "None":

    ##
    ##    Clear Job Queue:  having an active job in the queue will block
    ##                      out ability to clear the bootonce mode.  This can
    ##                      cause the iDRAC to reset, which may take up to
    ##                      90 secs.
    ##

    print("Attempting to clear job queue", file=sys.stderr)

    url      = 'https://%s/redfish/v1/Managers/iDRAC.Embedded.1/Oem/Dell/DellJobService/Actions/DellJobService.DeleteJobQueue' % bmc_ip
    headers  = {'content-type': 'application/json'}
    payload  = {"JobID": "JID_CLEARALL_FORCE"}

    response = requests.post(url, data=json.dumps(payload), headers=headers, auth=(bmc_username, bmc_password), verify=False)
    
    result_code = response.status_code
    
    if result_code != 200:
        print("FATAL: clear job queue result code %s returned" % result_code)
        print(response.json())
        sys.exit(1)
    else:
        print("SUCCESS: job queue cleared, result code: %s" % result_code)
   

    ## 
    ##    Clear Bootonce Flag
    ## 

    url      = 'https://%s/redfish/v1/Systems/System.Embedded.1' % bmc_ip
    headers  = {'content-type': 'application/json'}

    if override_mode == "UEFI":
        print("Setting UEFI boot-once target: %s" % "None")
        payload  = {'Boot':{'BootSourceOverrideTarget':'None', 'BootSourceOverrideEnabled': 'Disabled'}}

    else:
        print("Setting BIOS boot-once target: Pxe")
        payload  = {'Boot':{'BootSourceOverrideTarget':'None', 'BootSourceOverrideEnabled': 'Disabled'}}

    response = requests.patch(url, data=json.dumps(payload), headers=headers, auth=(bmc_username, bmc_password), verify=False)

    result_code = response.status_code

    if result_code != 200:
        print("FATAL: clear boot-once result code %s returned" % result_code)
        print(response.json())
        sys.exit(1)
    else:
        print("SUCCESS: boot-once cleared")

else:
    print("SUCCESS: no boot-once detected")

