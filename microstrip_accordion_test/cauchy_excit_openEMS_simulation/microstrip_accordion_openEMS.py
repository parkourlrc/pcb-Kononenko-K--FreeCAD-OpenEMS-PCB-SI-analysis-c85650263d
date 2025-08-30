# OpenEMS FDTD Analysis Automation Script
#
# To be run with python.
# FreeCAD to OpenEMS plugin by Lubomir Jagos, 
# see https://github.com/LubomirJagos/FreeCAD-OpenEMS-Export
#
# This file has been automatically generated. Manual changes may be overwritten.
#
### Import Libraries
import math
import numpy as np
import os, tempfile, shutil
from pylab import *
import csv
import CSXCAD
from openEMS import openEMS
from openEMS.physical_constants import *

#
# FUNCTION TO CONVERT CARTESIAN TO CYLINDRICAL COORDINATES
#     returns coordinates in order [theta, r, z]
#
def cart2pol(pointCoords):
	theta = np.arctan2(pointCoords[1], pointCoords[0])
	r = np.sqrt(pointCoords[0] ** 2 + pointCoords[1] ** 2)
	z = pointCoords[2]
	return theta, r, z

#
# FUNCTION TO GIVE RANGE WITH ENDPOINT INCLUDED arangeWithEndpoint(0,10,2.5) = [0, 2.5, 5, 7.5, 10]
#     returns coordinates in order [theta, r, z]
#
def arangeWithEndpoint(start, stop, step=1, endpoint=True):
	if start == stop:
		return [start]

	arr = np.arange(start, stop, step)
	if endpoint and arr[-1] + step == stop:
		arr = np.concatenate([arr, [stop]])
	return arr

# Change current path to script file folder
#
abspath = os.path.abspath(__file__)
dname = os.path.dirname(abspath)
os.chdir(dname)
## constants
unit    = 0.001 # Model coordinates and lengths will be specified in mm.
fc_unit = 0.001 # STL files are exported in FreeCAD standard units (mm).

## switches & options
draw_3d_pattern = 0  # this may take a while...
use_pml = 0          # use pml boundaries instead of mur

currDir = os.getcwd()
print(currDir)

# setup_only : dry run to view geometry, validate settings, no FDTD computations
# debug_pec  : generated PEC skeleton (use ParaView to inspect)
debug_pec = False
setup_only = False

## prepare simulation folder
Sim_Path = os.path.join(currDir, 'simulation_output')
Sim_CSX = 'microstrip_accordion.xml'
if os.path.exists(Sim_Path):
	shutil.rmtree(Sim_Path)   # clear previous directory
	os.mkdir(Sim_Path)    # create empty simulation folder

## setup FDTD parameter & excitation function
max_timesteps = 1000000
min_decrement = 1e-05 # 10*log10(min_decrement) dB  (i.e. 1E-5 means -50 dB)
CSX = CSXCAD.ContinuousStructure()
FDTD = openEMS(NrTS=max_timesteps, EndCriteria=min_decrement, OverSampling=100)
FDTD.SetCSX(CSX)

#######################################################################################################################################
# BOUNDARY CONDITIONS
#######################################################################################################################################
BC = ["PML_8","PML_8","PML_8","PML_8","PML_8","PML_8"]
FDTD.SetBoundaryCond(BC)

#######################################################################################################################################
# COORDINATE SYSTEM
#######################################################################################################################################
def mesh():
	x,y,z

mesh.x = np.array([]) # mesh variable initialization (Note: x y z implies type Cartesian).
mesh.y = np.array([])
mesh.z = np.array([])

openEMS_grid = CSX.GetGrid()
openEMS_grid.SetDeltaUnit(unit) # First call with empty mesh to set deltaUnit attribute.

#######################################################################################################################################
# EXCITATION custom
#######################################################################################################################################
f0 = 4.0*1000000000.0
fc = 0.0;
FDTD.SetCustomExcite(b'(1e-11) * ((1e-11 )/ (t^2 + (1e-11)^2))', f0, f0/2)
max_res = 0

#######################################################################################################################################
# MATERIALS AND GEOMETRY
#######################################################################################################################################
materialList = {}

## MATERIAL - FR4
materialList['FR4'] = CSX.AddMaterial('FR4')

materialList['FR4'].SetMaterialProperty(epsilon=4.6, mue=1)
materialList['FR4'].AddPolyhedronReader(os.path.join(currDir,'microstrip_accordion_test_PCB_gen_model.stl'), priority=9900).ReadFile()

## MATERIAL - PEC
materialList['PEC'] = CSX.AddMetal('PEC')

materialList['PEC'].AddPolyhedronReader(os.path.join(currDir,'microstrip_accordion_test_copper002 (Solid)_gen_model.stl'), priority=10000).ReadFile()

## MATERIAL - air
materialList['air'] = CSX.AddMaterial('air')

materialList['air'].SetMaterialProperty(epsilon=1, mue=1)
materialList['air'].AddPolyhedronReader(os.path.join(currDir,'air_gen_model.stl'), priority=9800).ReadFile()


#######################################################################################################################################
# GRID LINES
#######################################################################################################################################

## GRID - xyz - air (Fixed Distance)
mesh.x = np.delete(mesh.x, np.argwhere((mesh.x >= -20) & (mesh.x <= 20)))
mesh.x = np.concatenate((mesh.x, arangeWithEndpoint(-20,20,0.5)))
mesh.y = np.delete(mesh.y, np.argwhere((mesh.y >= -26) & (mesh.y <= 14)))
mesh.y = np.concatenate((mesh.y, arangeWithEndpoint(-26,14,0.5)))
mesh.z = np.delete(mesh.z, np.argwhere((mesh.z >= -5) & (mesh.z <= 5)))
mesh.z = np.concatenate((mesh.z, arangeWithEndpoint(-5,5,0.5)))

## GRID - zfine - efield (Fixed Distance)
mesh.z = np.delete(mesh.z, np.argwhere((mesh.z >= 0.1) & (mesh.z <= 0.15)))
mesh.z = np.concatenate((mesh.z, arangeWithEndpoint(0.1,0.15,0.025)))

## GRID - zfine - hfield (Fixed Distance)
mesh.z = np.delete(mesh.z, np.argwhere((mesh.z >= 0.05) & (mesh.z <= 0.1)))
mesh.z = np.concatenate((mesh.z, arangeWithEndpoint(0.05,0.1,0.025)))

## GRID - zfine - microstrip_accordion_test_copper002 (Solid) (Fixed Distance)
mesh.z = np.delete(mesh.z, np.argwhere((mesh.z >= -0.035) & (mesh.z <= 0.235)))
mesh.z = np.concatenate((mesh.z, arangeWithEndpoint(-0.035,0.235,0.025)))

## GRID - xyfine - microstrip_accordion_test_copper002 (Solid) (Fixed Distance)
mesh.x = np.delete(mesh.x, np.argwhere((mesh.x >= -14.4995) & (mesh.x <= 14.4995)))
mesh.x = np.concatenate((mesh.x, arangeWithEndpoint(-14.4995,14.4995,0.1)))
mesh.y = np.delete(mesh.y, np.argwhere((mesh.y >= -14.5362) & (mesh.y <= 14.5162)))
mesh.y = np.concatenate((mesh.y, arangeWithEndpoint(-14.5362,14.5162,0.1)))

openEMS_grid.AddLine('x', mesh.x)
openEMS_grid.AddLine('y', mesh.y)
openEMS_grid.AddLine('z', mesh.z)

#######################################################################################################################################
# PORTS
#######################################################################################################################################
port = {}
portNamesAndNumbersList = {}
## PORT - portin - portin
portStart = [ -0.37, -14.5, 0 ]
portStop  = [ 0.13, -14, 0.21 ]
portR = 50
portUnits = 1
portExcitationAmplitude = 1000.0
portDirection = 'z'
port[1] = FDTD.AddLumpedPort(port_nr=1, R=portR*portUnits, start=portStart, stop=portStop, p_dir=portDirection, priority=9700, excite=1.0*portExcitationAmplitude)
portNamesAndNumbersList["portin"] = 1;

#######################################################################################################################################
# PROBES
#######################################################################################################################################
nf2ffBoxList = {}
dumpBoxList = {}
probeList = {}

# PROBE - efield - efield
dumpboxName = "efield_efield"
dumpBoxList[dumpboxName] = CSX.AddDump(dumpboxName, dump_type=0, dump_mode=2)
dumpboxStart = [ -20, -26, 0.1 ]
dumpboxStop  = [ 20, 14, 0.15 ]
dumpBoxList[dumpboxName].AddBox(dumpboxStart, dumpboxStop)

# PROBE - hfield - hfield
dumpboxName = "hfield_hfield"
dumpBoxList[dumpboxName] = CSX.AddDump(dumpboxName, dump_type=1, dump_mode=2)
dumpboxStart = [ -20, -26, 0.05 ]
dumpboxStop  = [ 20, 14, 0.1 ]
dumpBoxList[dumpboxName].AddBox(dumpboxStart, dumpboxStop );

#######################################################################################################################################
# RUN
#######################################################################################################################################
### Run the simulation
CSX_file = os.path.join(Sim_Path, Sim_CSX)
if not os.path.exists(Sim_Path):
	os.mkdir(Sim_Path)
CSX.Write2XML(CSX_file)
from CSXCAD import AppCSXCAD_BIN
os.system(AppCSXCAD_BIN + ' "{}"'.format(CSX_file))

FDTD.Run(Sim_Path, verbose=3, cleanup=True, setup_only=setup_only, debug_pec=debug_pec)
