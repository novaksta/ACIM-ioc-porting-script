import sys

if(len(sys.argv)<2):
    filename1 = 'EVALSTDRIVE101.json'
    filename2 = 'VF.ioc'

elif(len(sys.argv)<3):
    filename1 = sys.argv[1]
    filename2 = 'VF.ioc'
else:
    filename1 = sys.argv[1]
    filename2 = sys.argv[2]


print("please select IPM15B as ioc reference -- selected: "+filename2)

import json

def readBoard(fil):
    f = open(fil)
    js = json.load(f)
    f.close()

    if("MotorControlConnector" != js['motorDrives'][0]['connectorType']):
        print("SEVERE WARNING: not MC Connector board -- please check pinout changes")
        #quit()

    a = {}

    a["MotorControl.M1_POWERBOARD_NAME"] = js["name"]
    a["MotorControl.WB_UI_PW_BOARD_MIN_VOLTAGE"] = js['motorDrives'][0]['minRatedVoltage'] #assume this is M1 and should be used
    a["MotorControl.M1_UD_VOLTAGE_THRESHOLD_V"] = js['motorDrives'][0]['minRatedVoltage'] #assume this is M1 and should be used
    a["MotorControl.WB_UI_PW_BOARD_MAX_VOLTAGE"] = js['motorDrives'][0]['maxRatedVoltage']
    a["MotorControl.WB_UI_PW_BOARD_MAX_RATED_CURRENT"] = js['motorDrives'][0]['maxRatedCurrent']

    currentSensing = None
    phaseVoltageGeneration = None
    vbusSensing = None
    temperatureSensing = None
    driverProtection = None
    ovcProtection = None

    for feat in js['motorDrives'][0]['features']:
        if (feat["type"] == "CurrentSensing"):
            currentSensing = feat
        if (feat["type"] == "PhaseVoltageGeneration"):
            phaseVoltageGeneration = feat
        if (feat["type"] == "VBusSensing"):
            vbusSensing = feat
        if (feat["type"] == "TemperatureSensing"):
            temperatureSensing = feat['hwVariants'][0]
        if (feat["type"] == "DriverProtection"):
            driverProtection = feat['hwVariants'][0]
        if (feat["type"] == "OverCurrentProtection"):
            ovcProtection = feat['hwVariants'][0]

    #currentSensing
    a["MotorControl.M1_TRISE_NS"] = currentSensing['tRise']

    variant = None
    for var in currentSensing['hwVariants']:
        if(var['type']=='ThreeShunt_AmplifiedCurrents'):
            variant = var

    a["MotorControl.M1_RSHUNT"] = variant['shuntResistor']
    a["MotorControl.MAX_READABLE_CURRENT"] = variant['amplifyingNetworkImax']
    #a["amplifyingNetworkVm"] = variant['amplifyingNetworkVm']
    a["MotorControl.M1_AMPLIFICATION_GAIN"] = variant['amplifyingNetworkPrating']
    #a["offsetNetworkAttenuation"] = variant['offsetNetworkAttenuation']
    #a["opAmpGain"] = variant['opAmpGain']
    a["MotorControl.WB_UI_VPOL"] = variant['polarizationOffset']

    #PWM generation
    a["MotorControl.M1_PWM_DRIVER_PN"] = phaseVoltageGeneration["driverName"]
    a["MotorControl.WB_UI_MAX_PWMFREQUENCY"] = phaseVoltageGeneration["maxSwitchingFreq"] *1000
    a["MotorControl.M1_TNOISE_NS"] = phaseVoltageGeneration["tNoise"]
    
    a["MotorControl.SW_DEADTIME_NS"] = int((phaseVoltageGeneration["minDeadTime"] + phaseVoltageGeneration["hwVariants"][0]["deadTime"])/2)
    a["MotorControl.M1_SW_DEADTIME_NS"] = a["MotorControl.SW_DEADTIME_NS"]
    
    
    if(phaseVoltageGeneration["hwVariants"][0]["highSideSwitchesDrivingPolarity"] == "Active high"):
        a["MotorControl.PHASE_UH_POLARITY"] = "L_ACTIVE_HIGH"
        a["MotorControl.PHASE_VH_POLARITY"] = "L_ACTIVE_HIGH"
        a["MotorControl.PHASE_WH_POLARITY"] = "L_ACTIVE_HIGH"

        a["PA8.GPIO_PuPd"] = "GPIO_PULLDOWN"
        a["PA9.GPIO_PuPd"] = "GPIO_PULLDOWN"
        a["PA10.GPIO_PuPd"] = "GPIO_PULLDOWN"

        a["TIM1.OCIdleState_1"] = "TIM_OCIDLESTATE_RESET"
        a["TIM1.OCIdleState_2"] = "TIM_OCIDLESTATE_RESET"
        a["TIM1.OCIdleState_3"] = "TIM_OCIDLESTATE_RESET"
        #a["TIM1.OCIdleState_4"] = "TIM_OCIDLESTATE_RESET"

        a["TIM1.OCPolarity_1"] = "TIM_OCPOLARITY_HIGH"
        a["TIM1.OCPolarity_2"] = "TIM_OCPOLARITY_HIGH"
        a["TIM1.OCPolarity_3"] = "TIM_OCPOLARITY_HIGH"
        #a["TIM1.OCPolarity_4"] = "TIM_OCPOLARITY_HIGH"


    else:
        a["MotorControl.PHASE_UH_POLARITY"] = "L_ACTIVE_LOW"
        a["MotorControl.PHASE_VH_POLARITY"] = "L_ACTIVE_LOW"
        a["MotorControl.PHASE_WH_POLARITY"] = "L_ACTIVE_LOW"
        
        a["PA8.GPIO_PuPd"] = "GPIO_PULLUP"
        a["PA9.GPIO_PuPd"] = "GPIO_PULLUP"
        a["PA10.GPIO_PuPd"] = "GPIO_PULLUP"

        a["TIM1.OCIdleState_1"] = "TIM_OCIDLESTATE_SET"
        a["TIM1.OCIdleState_2"] = "TIM_OCIDLESTATE_SET"
        a["TIM1.OCIdleState_3"] = "TIM_OCIDLESTATE_SET"
        #a["TIM1.OCIdleState_4"] = "TIM_OCIDLESTATE_SET"

        a["TIM1.OCPolarity_1"] = "TIM_OCPOLARITY_LOW"
        a["TIM1.OCPolarity_2"] = "TIM_OCPOLARITY_LOW"
        a["TIM1.OCPolarity_3"] = "TIM_OCPOLARITY_LOW"
        #a["TIM1.OCPolarity_4"] = "TIM_OCPOLARITY_LOW"

    """
    <H|L>
    <a["PA7.GPIO_PuPd"] = "GPIO_PULLUP"|a["PA7.GPIO_PuPd"] = "GPIO_PULLDOWN">
    <a["PB0.GPIO_PuPd"] = "GPIO_PULLUP"|a["PB0.GPIO_PuPd"] = "GPIO_PULLDOWN">
    <a["PB1.GPIO_PuPd"] = "GPIO_PULLUP"|a["PB1.GPIO_PuPd"] = "GPIO_PULLDOWN">
    >
    
    """
    if(phaseVoltageGeneration["hwVariants"][0]["lowSideSwitchesDrivingPolarity"] == "Active high"):
        a["MotorControl.PHASE_UL_POLARITY"] = "L_ACTIVE_HIGH"
        a["MotorControl.PHASE_VL_POLARITY"] = "L_ACTIVE_HIGH"
        a["MotorControl.PHASE_WL_POLARITY"] = "L_ACTIVE_HIGH"

        a["PA7.GPIO_PuPd"] = "GPIO_PULLDOWN"
        a["PB0.GPIO_PuPd"] = "GPIO_PULLDOWN"
        a["PB1.GPIO_PuPd"] = "GPIO_PULLDOWN"

        a["TIM1.OCNIdleState_1"] = "TIM_OCNIDLESTATE_RESET"
        a["TIM1.OCNIdleState_2"] = "TIM_OCNIDLESTATE_RESET"
        a["TIM1.OCNIdleState_3"] = "TIM_OCNIDLESTATE_RESET"

        a["TIM1.OCNPolarity_1"] = "TIM_OCNPOLARITY_HIGH"
        a["TIM1.OCNPolarity_2"] = "TIM_OCNPOLARITY_HIGH"
        a["TIM1.OCNPolarity_3"] = "TIM_OCNPOLARITY_HIGH"

    else:
        a["MotorControl.PHASE_UL_POLARITY"] = "L_ACTIVE_LOW"
        a["MotorControl.PHASE_VL_POLARITY"] = "L_ACTIVE_LOW"
        a["MotorControl.PHASE_WL_POLARITY"] = "L_ACTIVE_LOW"

        a["PA7.GPIO_PuPd"] = "GPIO_PULLUP"
        a["PB0.GPIO_PuPd"] = "GPIO_PULLUP"
        a["PB1.GPIO_PuPd"] = "GPIO_PULLUP"
        
        a["TIM1.OCNIdleState_1"] = "TIM_OCNIDLESTATE_SET"
        a["TIM1.OCNIdleState_2"] = "TIM_OCNIDLESTATE_SET"
        a["TIM1.OCNIdleState_3"] = "TIM_OCNIDLESTATE_SET"

        a["TIM1.OCNPolarity_1"] = "TIM_OCNPOLARITY_LOW"
        a["TIM1.OCNPolarity_2"] = "TIM_OCNPOLARITY_LOW"
        a["TIM1.OCNPolarity_3"] = "TIM_OCNPOLARITY_LOW"

    
    a["MotorControl.HW_DEAD_TIME_NS"] = phaseVoltageGeneration["hwVariants"][0]["deadTime"]
    a["MotorControl.M1_HW_DEAD_TIME_NS"] = phaseVoltageGeneration["hwVariants"][0]["deadTime"]

    #VBusSensing
    a["MotorControl.M1_VBUS_PARTITIONING_FACTOR"] = 1/vbusSensing['busVoltageDivider']

    #TemperatureSensing
    a["MotorControl.M1_V0_V"] = temperatureSensing['v0']/1000.0
    a["MotorControl.M1_T0_C"] = temperatureSensing['t0']
    a["MotorControl.M1_dV_dT"] = temperatureSensing['gain']/1000.0
    a["MotorControl.M1_OV_TEMPERATURE_THRESHOLD_C"] = temperatureSensing['maxSensorTemperature']
    a["MotorControl.M1_T_MAX"] = temperatureSensing['maxSensorTemperature']

    #protection
    if(driverProtection is not None):
        a["DPTriggerFilterDuration"] = driverProtection['DPTriggerFilterDuration']
        a["DPSignalPolarity"]  = driverProtection['DPSignalPolarity']
    else:
        if(ovcProtection is not None):
            a["DPTriggerFilterDuration"] = 0 #TODO
            a["DPSignalPolarity"]  = ovcProtection['OCSignalPolarity']
            print("Warning: OVC TBD")

    if ((driverProtection is None)and(ovcProtection is None)):
        print("Warning: No protection")

    return a

a = readBoard(filename1)

f = open(filename1+'out.json','w')
json.dump(a,f)
f.close()

f = open(filename2)
lines = f.readlines()
f.close()
lines = [i.split('=') for i in lines]

cnt = 0
f =open(filename2[:-4] +'-out-'+filename1[:-5]+'.ioc','w')
for line in lines:
    if line[0] in a:
        line[1] = str(a[line[0]])+'\n'
        cnt +=1
    for i in range(len(line)):
        f.write(line[i])
        if(len(line)-1 > i):
            f.write('=')
print(cnt,' entries changed of', len(a) ,' struct len')



if(a["DPSignalPolarity"] == None):
    quit()
